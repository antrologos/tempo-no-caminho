"""Provas sintéticas sem rede e sem chaves pessoais."""
import json
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
from unittest import TestCase

from .. import collect, sources
from .metrics import crps, evaluate, pinball
from .models import Example, experiment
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
    rows = [s for s in report["scores"] if s["target"] == target]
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
                         ["0-1h", "1-6h", "6-24h", "24-72h", "72-168h", "168h+"])


class ArchiveTests(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def save(self, name, rows, decision=None, ident="10"):
        collect.save(self.root/f"{name}-{ident}.json", name, rows, [], [],
                     decision or (END-7*H if name == "forecasts" else END+3*H))

    def score(self):
        report = evaluate_archive(self.root, CUTOFF, train=True)
        json.dumps(report, allow_nan=False)
        self.assertIs(report["publish_allowed"], False)
        for trial in report["experiments"].values():
            self.assertEqual(trial["status"], "insufficient_support")
        return report

    def test_timing_and_duplicates(self):
        self.save("observations", [observation(visibility_m=850),
                                    dict(observation(visibility_m=10001), retrieved_at=sources.iso(END+2*H)),
                                    observation(True, precipitation_mm=1.5)])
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
        for key in ("rain_ge_0.2mm", "NOAA-GHCNh/rain_ge_0.2mm"):
            self.assertEqual(report["experiments"][key]["windows"]["test"]["n"], 1)

    def test_present_rain_is_separate_from_accumulations(self):
        self.save("observations", [observation(rain=True)])
        self.save("forecasts", [forecast(weather_code=63, precipitation_mm=2)])
        report = self.score()
        self.assertEqual(get(report, "rain_present_wmo", "hits"), 1)
        self.assertEqual(get(report, "rain_ge_0.2mm"), 0)
        self.assertNotIn("rain_present_wmo", report["experiments"])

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
                yield Example(t, t+H, t+2*H, "Sul", "A" if j<6 else "B", "0-1h", x, y, "P"+str(j))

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
        self.assertNotEqual(second["scores"], trial["scores"])

    def test_guard_for_missing_days_and_late_observations(self):
        from dataclasses import replace
        rows = [replace(r, known=CUTOFF-H) for r in self.generated()]
        trial = experiment(rows, ("a", "b"), CUTOFF)
        self.assertEqual(trial["status"], "insufficient_support")
        self.assertEqual(trial["windows"]["fit"]["n"], 0)
        self.assertNotIn("posterior", trial)
