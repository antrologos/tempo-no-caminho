"""Provas sintéticas sem rede e sem chaves pessoais."""
import json
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
from unittest import TestCase

from .. import collect, sources
from .metrics import crps, evaluate, pinball
from .models import Example, balance, experiment
from .report import UTC, evaluate_archive, horizon, utc

END = datetime(2026, 1, 11, 12, tzinfo=UTC)
CUTOFF = END + timedelta(days=2)
H = timedelta(hours=1)


def forecast(model="ecmwf_ifs", **values):
    return dict(point_id="X", region="Sudeste", corridor="A", source="open-meteo",
                kind="forecast", model=model, valid_at=sources.iso(END), duration_minutes=60,
                retrieved_at=sources.iso(END - 7*H), quality="ok", values=values)


def observation(inmet=False, **values):
    return dict(point_id="X", source="INMET" if inmet else "NOAA-AWC", station_id="S",
                model="automatic" if inmet else "METAR", valid_at=sources.iso(END),
                distance_km=2.5, elevation_delta_m=-5, duration_minutes=60,
                retrieved_at=sources.iso(END+H), quality="ok", kind="observation", values=values)


def get(report, target, key="n"):
    model = "ensemble_gfs_seamless" if target.startswith("ensemble") or "crps" in target else "ecmwf_ifs"
    rows = [s for s in report["scores"] if s["target"] == target and s["model"] == model]
    if len(rows) != 1:
        raise AssertionError(rows)
    return rows[0][key]


class MetricsTests(TestCase):
    def test_denominators_and_brier(self):
        pairs = [(0.9, y) for y in (0, 0, 0, 1, 1, 1)]
        z = evaluate(pairs+[(None, 0), (0.9, None)])
        self.assertAlmostEqual(z["brier"], 0.41)
        self.assertEqual((z["hits"], z["false_alarms"], z["misses"]), (3, 3, 0))
        self.assertEqual((z["pod"], z["far"], z["csi"]), (1, 0.5, 0.5))
        self.assertEqual(z["reliability"][0]["frequency"], 0.5)
        self.assertEqual(z["coverage"], 6/8)
        dry = evaluate([(0.1, 0)])
        self.assertEqual((dry["pod"], dry["far"], dry["csi"]), (None, None, None))

    def test_quantiles(self):
        self.assertAlmostEqual(pinball(.1, 1, 2), .1)
        self.assertAlmostEqual(pinball(.1, 2, 1), .9)
        self.assertAlmostEqual(crps([0, 1], 1), .25)
        with self.assertRaises(ValueError):
            crps([], 1)

    def test_time(self):
        self.assertEqual(utc("2026-01-11T09:00:00-03:00"), END)
        with self.assertRaises(ValueError):
            utc("2026-01-11T09:00:00")
        self.assertEqual([horizon(h) for h in (0, 1, 6, 24, 72, 168)],
                         ["0-1h", "1-6h", "6-12h", "24-42h", "72-168h", "168h+"])


class ArchiveTests(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def save(self, name, rows, decision=None, ident="10", panel=sources.POINTS):
        path = self.root/f"{name}-{ident}.json"
        collect.save(path, name, rows, [], [],
                     decision or (END-7*H if name == "forecasts" else END+3*H), panel=panel)
        return path

    def score(self):
        report = evaluate_archive(self.root, CUTOFF, train=True)
        json.dumps(report, allow_nan=False)
        self.assertIs(report["publish_allowed"], False)
        for trial in report["experiments"].values():
            self.assertEqual(trial["status"], "insufficient_support")
        return report

    def test_timing_and_duplicates(self):
        self.save("observations", [observation(visibility_m=850)], decision=END+H)
        self.save("observations", [dict(observation(visibility_m=10001), retrieved_at=sources.iso(END+2*H)),
                                    observation(True, precipitation_mm=1.5)], ident="11")
        f = forecast(visibility_m=890, precipitation_mm=3)
        self.save("forecasts", [f, f.copy(), dict(f, source="Weather API"),
                                dict(f, model="google-maps"),
                                dict(f, issued_at=sources.iso(END-6*H)),
                                dict(f, available_at=sources.iso(END-6*H))])
        result = self.score()
        self.assertEqual(get(result, "visibility_lt_1000m", "false_alarms"), 1)
        self.assertEqual(get(result, "rain_mm", "mae"), 1.5)
        self.assertEqual(get(result, "rain_ge_2mm", "false_alarms"), 1)
        self.assertEqual(result["counts"]["excluded_provenance"], 2)
        self.assertEqual(result["counts"]["future_source"], 2)
        self.assertEqual(result["counts"]["duplicate_forecast"], 1)
        # No corte anterior à revisão o boletim original ainda é o único conhecido.
        earlier = evaluate_archive(self.root, END+1.5*H)
        self.assertEqual(get(earlier, "visibility_lt_1000m", "hits"), 1)

    def test_manifest_integrity_and_duplicate_batch(self):
        self.save("forecasts", [forecast(precipitation_mm=2)])
        self.save("forecasts", [forecast(precipitation_mm=2)], ident="11")
        with self.assertRaisesRegex(ValueError, "Decisão repetida"):
            self.score()
        (self.root/"forecasts-10.jsonl.gz").write_bytes(b"truncated")
        with self.assertRaisesRegex(ValueError, "manifesto"):
            self.score()

    def test_ghcnh_is_separate_from_inmet(self):
        gauge = dict(observation(True, precipitation_mm=5), source="NOAA-GHCNh", model="GHCNh",
                     station_id="BRM00081682", interval_start=sources.iso(END-H),
                     observed_at=sources.iso(END))
        self.save("ghcnh", [gauge, dict(gauge, distance_km=6), dict(gauge, elevation_delta_m=-101),
                            dict(gauge, duration_minutes=360), dict(gauge, interval_start=None),
                            dict(gauge, valid_at=sources.iso(END-H))])
        # Outra janela de 30 dias contém a mesma hora. Somente um rótulo.
        self.save("ghcnh", [dict(gauge, retrieved_at=sources.iso(END+25*H))],
                  decision=END+26*H, ident="11")
        self.save("observations", [observation(True, precipitation_mm=0)])
        self.save("forecasts", [forecast(m, precipitation_mm=5) for m in sources.MODELS])
        self.save("hindcasts", [dict(forecast(sources.WN3, p50_mm=5), kind="hindcast",
                                      retrieved_at=sources.iso(END+2*H))])
        # Três dias depois a observação pertence à amostra de teste.
        report = evaluate_archive(self.root, END+72*H, train=True)
        scores = {s["source"]: s for s in report["scores"]
                  if s["target"] == "rain_mm" and s["model"] == "ecmwf_ifs"}
        self.assertEqual(report["counts"]["observed_site_hours"], 2)
        self.assertEqual(scores["NOAA-GHCNh"]["n"], 1)
        self.assertEqual(scores["NOAA-GHCNh"]["mae"], 0)
        self.assertEqual(scores["INMET"]["mae"], 5)
        self.assertEqual(report["counts"]["station_unmatched"], 2)
        self.assertEqual(report["counts"]["interval_incompatible"], 3)
        self.assertFalse(any(r["source"] == "NOAA-GHCNh" and r["target"].startswith("gust")
                             for r in report["scores"]))
        self.assertEqual({r["source"]: r["mean_pinball_mm"] for r in report["retrospective_only"]},
                         {"INMET": 2.5, "NOAA-GHCNh": 0})
        trials = report["experiments"]
        self.assertEqual(trials["rain_ge_0.2mm"]["windows"]["test"]["n"], 1)
        self.assertEqual(trials["NOAA-GHCNh/rain_ge_0.2mm"]["windows"]["test"]["n"], 0)
        self.assertEqual(report["counts"]["training_overlap_inmet"], 1)

    def test_open_batch_and_late_revision(self):
        self.save("forecasts", [forecast(m, precipitation_mm=1) for m in sources.MODELS])
        self.save("observations", [observation(True, precipitation_mm=1)])
        self.assertEqual(get(evaluate_archive(self.root, END+2*H), "rain_mm"), 0)
        self.save("observations", [observation(True, precipitation_mm=0)], ident="rev",
                  decision=END+timedelta(days=31))
        result = evaluate_archive(self.root, END+timedelta(days=150), train=True)
        fit = result["experiments"]["rain_ge_0.2mm"]["windows"]["fit"]
        self.assertEqual(fit["event_days"], 1)
        # O diagnóstico atual já conhece a revisão. O treino histórico não.
        self.assertEqual(get(result, "rain_mm", "mae"), 1)
        with self.assertRaises(ValueError):
            evaluate_archive(self.root, CUTOFF, train=True, days=30)

    def test_metar_withdrawal_does_not_rewrite_training(self):
        self.save("forecasts", [forecast(m, visibility_m=900) for m in sources.MODELS])
        original = observation(visibility_m=600)
        self.save("observations", [original])
        withdrawal = END+timedelta(days=31)
        self.save("observations", [dict(original, quality="suspect", retrieved_at=sources.iso(withdrawal))],
                  decision=withdrawal, ident="rev")
        # A revisão exatamente no corte ainda não está disponível.
        earlier = evaluate_archive(self.root, withdrawal, days=40)
        self.assertEqual(get(earlier, "visibility_lt_1000m", "hits"), 1)
        later = evaluate_archive(self.root, END+timedelta(days=150), train=True)
        self.assertEqual(get(later, "visibility_lt_1000m"), 0)
        self.assertEqual(later["counts"]["rejected_metar"], 1)
        fit = later["experiments"]["visibility_lt_1000m"]["windows"]["fit"]
        self.assertEqual((fit["n"], fit["event_hours"]), (1, 1))

    def test_suspect_metar_does_not_remove_other_report_in_same_hour(self):
        self.save("forecasts", [forecast(visibility_m=900)])
        stamp = sources.iso(END+H/12)
        alternative = dict(observation(visibility_m=2000), model="SPECI", valid_at=stamp)
        original = observation(visibility_m=600)
        self.save("observations", [alternative, original])
        self.save("observations", [dict(original, quality="suspect")], decision=END+4*H, ident="rev")
        self.assertEqual(get(self.score(), "visibility_lt_1000m", "false_alarms"), 1)
        self.save("observations", [original], decision=END+5*H, ident="fix")
        self.assertEqual(get(self.score(), "visibility_lt_1000m", "hits"), 1)

    def test_rejected_relay_and_out_of_range_amount(self):
        gauge = dict(observation(True, precipitation_mm=1), source="NOAA-GHCNh", model="GHCNh",
                     station_id="BRM00081682", interval_start=sources.iso(END-H))
        self.save("forecasts", [forecast(m, precipitation_mm=1, gust_kmh=60) for m in sources.MODELS])
        self.save("observations", [observation(True, precipitation_mm=501, gust_kmh=65)])
        self.save("ghcnh", [gauge])
        report = evaluate_archive(self.root, END+72*H, train=True)
        self.assertEqual(report["counts"]["invalid_observed_rain"], 1)
        self.assertEqual(get(report, "gust_ge_60kmh", "hits"), 1)
        self.assertEqual(report["experiments"]["rain_ge_0.2mm"]["windows"]["test"]["n"], 0)
        self.assertEqual(report["experiments"]["NOAA-GHCNh/rain_ge_0.2mm"]["windows"]["test"]["n"], 1)
        self.save("ghcnh", [dict(gauge, quality_flags={"rain": 1})], decision=END+4*H, ident="rev")
        later = evaluate_archive(self.root, END+72*H, train=True)
        self.assertFalse(any(r["n"] for r in later["scores"] if r["target"] == "rain_mm"))
        self.assertEqual(later["experiments"]["NOAA-GHCNh/rain_ge_0.2mm"]["windows"]["test"]["n"], 0)

    def test_wis2_withdrawal_preserves_past_and_allows_noaa(self):
        site = next(p for p in sources.stations() if p["archive_id"])
        point = site["point_id"]
        self.save("forecasts", [dict(forecast(m, precipitation_mm=1), point_id=point)
                                for m in sources.MODELS], ident="gauges-00", panel=sources.STATIONS)
        original = dict(observation(True, precipitation_mm=1), point_id=point,
                        station_id=site["inmet_id"] or site["wmo_id"], wmo_id=site["wmo_id"],
                        interval_start=sources.iso(END-H), distance_km=0)
        self.save("inmet", [original], ident="wis2-01", panel=sources.STATIONS)
        self.save("ghcnh", [dict(original, source="NOAA-GHCNh", model="GHCNh",
                                 station_id=site["archive_id"])],
                  ident="gauges-00", panel=sources.STATIONS)
        withdrawn = dict(original, quality="missing", distance_km=0.1,
                         retrieved_at=sources.iso(END+timedelta(days=31)))
        self.save("inmet", [withdrawn], decision=END+timedelta(days=31),
                  ident="wis2-02", panel=sources.STATIONS)
        current = evaluate_archive(self.root, END+timedelta(days=150), train=True)
        scores = {s["source"]: s["n"] for s in current["scores"]
                  if s["model"] == "ecmwf_ifs" and s["target"] == "rain_mm"}
        self.assertEqual(scores, {"INMET": 0, "NOAA-GHCNh": 1})
        trials = current["experiments"]
        self.assertEqual(trials["rain_ge_0.2mm"]["windows"]["fit"]["n"], 1)
        self.assertEqual(trials["NOAA-GHCNh/rain_ge_0.2mm"]["windows"]["fit"]["n"], 0)
        # Em uma janela encerrada após a retirada só a NOAA pode fornecer o rótulo.
        later = evaluate_archive(self.root, END+timedelta(days=40), train=True)["experiments"]
        self.assertEqual(later["rain_ge_0.2mm"]["windows"]["test"]["n"], 0)
        self.assertEqual(later["NOAA-GHCNh/rain_ge_0.2mm"]["windows"]["test"]["n"], 1)

    def test_overlap_within_horizon_and_model_coverage(self):
        self.save("observations", [observation(True, precipitation_mm=2)])
        early = dict(forecast(precipitation_mm=0), retrieved_at=sources.iso(END-8*H))
        self.save("forecasts", [early], decision=END-8*H, ident="01")
        self.save("forecasts", [forecast(precipitation_mm=2), forecast("gfs_seamless", precipitation_mm=2)])
        report = self.score()
        self.assertEqual(get(report, "rain_mm"), 1)
        self.assertEqual(get(report, "rain_mm", "mae"), 2)
        gfs = next(s for s in report["scores"] if s["model"] == "gfs_seamless" and s["target"] == "rain_mm")
        self.assertEqual((gfs["opportunities"], gfs["observations"], gfs["forecast_coverage"]), (1, 1, 0))
        self.assertEqual(get(report, "crps_mm", "coverage"), 0)
        self.assertIsNone(get(report, "crps_mm", "mean_crps"))

    def test_operational_hours_do_not_displace_regular_forecasts(self):
        site = sources.stations()[0]
        point = site["point_id"]
        rain = dict(observation(True, precipitation_mm=2), point_id=point,
                    station_id=site["inmet_id"] or site["wmo_id"], distance_km=0)
        self.save("inmet", [rain], panel=sources.STATIONS)
        # +13 e +12, com lotes fechados aos 30 minutos, caem na mesma
        # faixa de 6–12 h de antecedência em relação ao início da chuva.
        regular = END - 11.5*H
        rows = [dict(forecast(m, precipitation_mm=2), point_id=point,
                     retrieved_at=sources.iso(regular)) for m in sources.MODELS]
        self.save("forecasts", rows, regular, "gauges-00", sources.STATIONS)
        before = evaluate_archive(self.root, END+72*H, train=True)
        self.assertEqual(before["experiments"]["rain_ge_0.2mm"]["windows"]["test"]["n"], 1)
        earlier = regular - H
        extra = [dict(forecast(m, precipitation_mm=0), point_id=point,
                      retrieved_at=sources.iso(earlier), operational_only=True) for m in sources.MODELS]
        self.save("forecasts", extra, earlier, "gauges-23", sources.STATIONS)
        after = evaluate_archive(self.root, END+72*H, train=True)
        self.assertEqual(after["counts"]["operational_only"], len(extra))
        for field in ("scores", "seasonal", "experiments", "inventory"):
            self.assertEqual(after[field], before[field])

    def test_historical_stations_and_wis2_quality(self):
        gauge = dict(observation(True, precipitation_mm=3), source="NOAA-GHCNh", model="GHCNh",
                     station_id="BRM00081682", interval_start=sources.iso(END-H))
        self.save("ghcnh", [gauge, dict(gauge, station_id="BRM00086705", point_id="CO2A"),
                            dict(gauge, station_id="BRM00086734", point_id="CO1C")])
        self.save("inmet", [dict(observation(True, precipitation_mm=99), station_id="A202",
                                 point_id="other", quality_flags={"status": 1})])
        self.save("forecasts", [forecast(precipitation_mm=2)])
        report = self.score()
        self.assertEqual(report["counts"]["diagnostic_station"], 2)
        self.assertEqual(report["counts"]["quality_overlap_inmet"], 1)
        self.assertFalse(any(s["n"] for s in report["scores"]))

    def test_old_and_new_panel_same_decision(self):
        extra = next(p for p in sources.stations() if not p["archive_id"])
        key = extra["point_id"]
        old = self.save("forecasts", [forecast(precipitation_mm=1)])
        legacy = json.loads(old.read_bytes())
        legacy.pop("panel_file", None)
        old.write_bytes(collect.encode(legacy))
        later = dict(forecast(precipitation_mm=4, gust_kmh=51, wind_speed_kmh=20,
                             temperature_c=27, dew_point_c=18), point_id=key)
        self.save("forecasts", [later], ident="gauges-00", panel=sources.STATIONS)
        obs = dict(observation(True, precipitation_mm=4, temperature_c=26, dew_point_c=20,
                               wind_speed_kmh=26, gust_kmh=40), point_id=key, distance_km=0,
                   wind_average_minutes=10, station_id="A202", wmo_id=extra["wmo_id"])
        self.save("inmet", [obs], ident="wis2-10", panel=sources.STATIONS)
        self.save("observations", [dict(observation(True, precipitation_mm=1), station_id="A202")])
        report = self.score()
        self.assertEqual(report["site_hours_by_source"]["INMET"], 1)
        rows = {s["target"]: s for s in report["scores"]
                if s["panel"] == "stations.csv" and s["model"] == "ecmwf_ifs"}
        self.assertEqual(rows["gust_ge_45kmh"]["false_alarms"], 1)
        self.assertEqual(rows["gust_kmh"]["bias"], 11)
        self.assertEqual(rows["wind_speed_10min_kmh"]["bias"], -6)
        self.assertEqual(rows["temperature_c"]["mae"], 1)
        self.assertEqual(rows["dew_point_c"]["mae"], 2)
        self.assertEqual(rows["rain_mm"]["n"], 1)
        self.assertFalse(any(s["source"] == "NOAA-GHCNh" for s in rows.values()))
        legacy["panel_sha256"] = "invalid"
        old.write_bytes(collect.encode(legacy))
        with self.assertRaisesRegex(ValueError, "Painel desconhecido"):
            self.score()

    def test_provisional_cemaden_never_trains(self):
        site = sources.read_panel(sources.CEMADEN)[0]
        key = site["point_id"]
        self.save("forecasts", [dict(forecast(m, precipitation_mm=1), point_id=key)
                                for m in sources.MODELS], ident="cemaden-01", panel=sources.CEMADEN)
        rain = dict(observation(True, precipitation_mm=2), source="CEMADEN", model="pluviometro",
                    provisional=True, point_id=key, distance_km=0, elevation_delta_m=None,
                    interval_start=sources.iso(END-H), latitude=site["latitude"], longitude=site["longitude"],
                    station_lat=site["latitude"], station_lon=site["longitude"])
        self.save("cemaden", [rain, dict(rain, station_lat=0)], panel=sources.CEMADEN)
        report = self.score()
        self.assertEqual(get(report, "rain_mm", "mae"), 1)
        self.assertTrue(all(s["source"] == "CEMADEN" and s["provisional"] for s in report["scores"]))
        self.assertEqual(report["counts"]["station_unmatched"], 1)
        self.assertNotIn("CEMADEN", json.dumps(report["experiments"]))

    def test_cemaden_missing_and_suspect_withdraw_previous_measurement(self):
        site = sources.read_panel(sources.CEMADEN)[0]
        self.save("forecasts", [dict(forecast(precipitation_mm=1), point_id=site["point_id"])],
                  ident="cemaden-01", panel=sources.CEMADEN)
        rain = dict(observation(True, precipitation_mm=2), source="CEMADEN", model="pluviometro",
                    point_id=site["point_id"], distance_km=0, elevation_delta_m=None,
                    interval_start=sources.iso(END-H), latitude=site["latitude"], longitude=site["longitude"],
                    station_lat=site["latitude"], station_lon=site["longitude"])
        for i, quality in enumerate(("ok", "missing", "ok", "suspect"), start=1):
            self.save("cemaden", [dict(rain, quality=quality, retrieved_at=sources.iso(END+i*H))],
                      ident=str(i), decision=END+i*H, panel=sources.CEMADEN)
            report = self.score()
            expected = int(quality == "ok")
            self.assertEqual(get(report, "rain_mm"), expected)
            self.assertEqual(report["counts"]["observed_site_hours"], expected)
        self.assertEqual(report["counts"]["rejected_instrument"], 1)
        self.assertEqual(get(evaluate_archive(self.root, END+1.5*H), "rain_mm"), 1)

    def test_present_rain_is_separate_from_accumulations(self):
        self.save("observations", [observation(rain=True)])
        self.save("forecasts", [forecast(weather_code=63, precipitation_mm=2)])
        report = self.score()
        self.assertEqual(get(report, "rain_present_wmo", "hits"), 1)
        self.assertEqual(get(report, "rain_ge_0.2mm"), 0)
        self.assertNotIn("rain_present_wmo", report["experiments"])

    def test_unknown_weather_code_is_not_a_negative_prediction(self):
        self.save("observations", [observation(thunder=True, fog=True, rain=True)])
        self.save("forecasts", [forecast(weather_code=999)])
        report = self.score()
        for target in ("thunder", "fog", "rain_present_wmo"):
            self.assertEqual(get(report, target, "forecasts"), 0)
            self.assertIsNone(get(report, target, "brier"))

    def test_missing_is_not_dry(self):
        self.save("observations", [dict(observation(visibility_m=2000), distance_km=6),
                                     dict(observation(visibility_m=500), elevation_delta_m=-200),
                                     dict(observation(True, precipitation_mm=0), duration_minutes=360),
                                     dict(observation(visibility_m=700), quality="suspect")])
        self.save("forecasts", [forecast(precipitation_mm=2, visibility_m=2000)])
        report = self.score()
        self.assertIsNone(get(report, "visibility_lt_1000m", "brier"))
        self.assertIsNone(get(report, "rain_mm", "mae"))
        self.assertEqual(report["counts"]["station_unmatched"], 2)
        self.assertEqual(report["counts"]["interval_incompatible"], 1)

    def test_truncated_visibility_and_provider_probability(self):
        self.save("observations", [observation(visibility_m=1600, visibility_censored=True),
                                    observation(True, precipitation_mm=2.5)])
        self.save("forecasts", [forecast(visibility_m=2000, provider_probability=0.99)])
        report = self.score()
        self.assertEqual(get(report, "visibility_lt_1000m", "correct_negatives"), 1)
        self.assertEqual(get(report, "visibility_lt_2000m"), 0)
        self.assertEqual(get(report, "rain_ge_0.2mm"), 0)

    def test_no_partial_hours(self):
        self.save("observations", [observation(True, precipitation_mm=3), observation(fog=True)])
        self.save("forecasts", [forecast(precipitation_mm=1, weather_code=45)], END-H/2)
        report = self.score()
        self.assertFalse(any(r["source"] == "INMET" for r in report["scores"]))
        self.assertEqual(get(report, "fog", "hits"), 1)

    def test_members_and_hindcast_separation(self):
        self.save("observations", [observation(True, precipitation_mm=3)])
        self.save("forecasts", [forecast("ensemble_gfs_seamless", members_mm=[0]*30+[10])])
        history = dict(forecast(sources.WN3, p10_mm=1, p50_mm=2), kind="hindcast",
                       retrieved_at=sources.iso(END+2*H))
        self.save("hindcasts", [history])
        report = self.score()
        self.assertEqual(get(report, "ensemble_ge_0.2mm", "misses"), 1)
        self.assertAlmostEqual(get(report, "ensemble_ge_6mm", "brier"), (1/31)**2)
        self.assertAlmostEqual(get(report, "crps_mm", "mean_crps"), crps([0]*30+[10], 3))
        self.assertAlmostEqual(get(report, "twcrps_ge_6mm", "mean_crps"), crps([6]*30+[10], 6))
        self.assertEqual([r["mean_pinball_mm"] for r in report["retrospective_only"]], [.2, .5])
        self.assertNotIn(sources.WN3, json.dumps(report["experiments"]))

    def test_no_examples_when_missing_one_member(self):
        self.save("observations", [observation(True, precipitation_mm=3)])
        self.save("forecasts", [forecast("ensemble_gfs_seamless", members_mm=[0]*30+[None])])
        self.assertEqual(get(self.score(), "ensemble_ge_0.2mm"), 0)


class TrainingTests(TestCase):
    @staticmethod
    def generated():
        # 240 dias de treino, combinação e verificação. Previsões ruidosas.
        for i in range(240):
            t = CUTOFF - timedelta(days=240-i)
            for j in range(12):
                x = (int((i+j)%4 < 2), int((i+j)%3 == 0))
                y = x[0] if (i+j)%5 else 1-x[0]
                yield Example(t, t+H, t+2*H, "Sul" if j%6<3 else "Norte", "A" if j<6 else "B", "0-1h", x, y, "P"+str(j))

    def test_temporal_holdout_and_no_test_in_training(self):
        rows = list(self.generated())
        names = ("a", "b")
        trial = experiment(rows, names, CUTOFF, "B")
        self.assertEqual(trial["status"], "exploratory_only")
        self.assertEqual(trial["windows"]["fit"]["n"], 118*6)
        self.assertEqual(trial["windows"]["test"]["n"], 58*6)
        self.assertIsNotNone(trial["paired_R4_vs_R2"]["brier_skill_95"])
        weights = trial["posterior"]["contexts"]["Sul/0-1h"]["mean"]
        self.assertAlmostEqual(sum(weights), 1)
        self.assertGreater(weights[0], weights[1])
        from dataclasses import replace
        changed = [replace(r, y=1-r.y) if r.corridor == "B" else r for r in rows]
        second = experiment(changed, names, CUTOFF, "B")
        self.assertEqual(second["posterior"], trial["posterior"])
        self.assertEqual(second["calibration"], trial["calibration"])
        self.assertEqual(second["convex_weights"], trial["convex_weights"])
        self.assertGreater(trial["convex_weights"]["a"], trial["convex_weights"]["b"])
        self.assertIn("R1_equal_raw", trial["scores"])
        self.assertIn("paired_R4_vs_weighted", trial)
        region_test = experiment(rows, names, CUTOFF, region="Norte")
        self.assertEqual(set(region_test["windows"]["test"]["hours_by_region"]), {"Norte"})
        self.assertEqual(set(region_test["windows"]["fit"]["hours_by_region"]), {"Sul"})
        self.assertEqual(region_test["status"], "insufficient_support")
        self.assertNotEqual(second["scores"], trial["scores"])

    def test_single_station_and_regional_balance(self):
        from dataclasses import replace
        rows = list(self.generated())
        one = [replace(r, station="Castanhal", region="Norte") for r in rows]
        trial = experiment(one, ("a", "b"), CUTOFF)
        self.assertEqual(trial["status"], "insufficient_support")
        self.assertFalse(trial["windows"]["fit"]["geographical_support"])
        # Uma cópia em outro horizonte não deve duplicar a massa da estação.
        weights = balance(rows + [replace(rows[0], horizon="6-12h")])
        self.assertAlmostEqual(weights[0]+weights[-1], weights[1])
        self.assertTrue(all(w > 0 for w in weights))

    def test_guard_for_missing_days_and_late_observations(self):
        from dataclasses import replace
        rows = [replace(r, known=CUTOFF-H) for r in self.generated()]
        trial = experiment(rows, ("a", "b"), CUTOFF)
        self.assertEqual(trial["status"], "insufficient_support")
        self.assertEqual(trial["windows"]["fit"]["n"], 0)
        self.assertNotIn("posterior", trial)

    def test_embargo_and_ineligible_hours_have_distinct_counts(self):
        from dataclasses import replace
        row = next(self.generated())
        at = CUTOFF - timedelta(days=2)
        recent = replace(row, decision=at-H, valid=at, known=at+H)
        sample = [recent, replace(recent, horizon="6-12h", decision=at-8*H),
                  replace(recent, valid=at-H/2), replace(recent, point="future", known=CUTOFF)]
        test = experiment(sample, ("a", "b"), CUTOFF)["windows"]["test"]
        self.assertEqual((test["n"], test["embargoed_site_hours"]), (1, 1))
        self.assertEqual(test["valid_until_exclusive"], at.isoformat())
        self.assertIn("site_hours", test["blocked_by"])
        self.assertIn("geography", test["blocked_by"])
