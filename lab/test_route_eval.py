"""Teste sem rede das passagens simuladas e da elegibilidade temporal."""
from datetime import timedelta
import csv
import gzip
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import collect, route_eval as routes, sources as s

H = collect.HOUR
START = routes.FIRST
STOPS = (("IN81680", 0), ("IN81711", 4))


class RouteTests(TestCase):
    def test_design(self):
        points = {row["point_id"]:row for path in (s.STATIONS, s.CEMADEN) for row in s.read_panel(path)}
        regions = []
        used = set()
        for _, stops in routes.ROUTES:
            region, = {points[point]["region"] for point, _ in stops}
            regions.append(region)
            self.assertGreaterEqual(len(stops), 2)
            hours = [h for _, h in stops]
            self.assertEqual(hours, sorted(set(hours)))
            self.assertEqual(hours[0], 0)
            self.assertLess(hours[-1]*H, routes.STEP)
            for point, _ in stops:
                self.assertNotIn(point, used)
                used.add(point)
        self.assertEqual(len(set(regions)), 5)
        self.assertTrue(all(regions.count(region) == 2 for region in regions))

    def test_no_dry_default(self):
        score = routes.Score()
        for absent in (None, -1, float("nan"), True, "0", 999):
            score.add(STOPS, [absent, .5], [1, 0], .2)
            score.add(STOPS, [0, .5], [absent, 0], .2)
        t = score.summary()
        self.assertEqual(t["complete"], 0)
        self.assertEqual(t["unforecast_wet_points"], 6)
        self.assertEqual((t["missing_observation"], t["missing_forecast"]), (6, 6))
        self.assertEqual((t["false_alarms"], t["misses"]), (0, 0))
        self.assertEqual(t["checkpoints"]["n"], 12)
        self.assertIsNone(t["false_alarm_ratio"])
        self.assertIsNone(t["first_encounter"]["bias_h"])

    def test_partial_and_unpaired_do_not_count_as_complete(self):
        score = routes.Score()
        score.add(STOPS, [.6, .4], [1, 0], .2)       # completo
        score.add(STOPS, [0, None], [.2, 0], .2)     # previsão ausente
        score.add(STOPS, [.3, 0], [0, None], .2)     # observação ausente
        score.add(STOPS, [None, 0], [None, 0], .2)   # lacunas no mesmo ponto
        score.add(STOPS, [None, .5], [1, None], .2)  # nenhum par no mesmo ponto
        t = score.summary()
        self.assertEqual((t["scheduled"], t["complete"], t["partial"], t["no_pairs"]), (5, 1, 3, 1))
        self.assertEqual((t["only_missing_forecast"], t["only_missing_observation"], t["missing_both"]),
                         (1, 1, 2))
        self.assertEqual((t["hits"], t["misses"], t["false_alarms"], t["correct_negatives"]), (1, 0, 0, 0))
        self.assertEqual((t["checkpoints"]["opportunities"], t["checkpoints"]["n"]), (10, 5))
        partial = t["partial_checkpoints"]
        self.assertEqual((partial["opportunities"], partial["n"], partial["coverage"]), (6, 3, .5))
        self.assertEqual((partial["misses"], partial["false_alarms"], partial["correct_negatives"]), (1, 1, 1))

    def test_hit_wrong_place_and_timing(self):
        score = routes.Score()
        score.add(STOPS, [.30, 0], [0, .2], .2)
        score.add(STOPS, [0, .31], [1, 0], .2)
        score.add(STOPS, [.5, 0], [.5, 0], .2)
        score.add(STOPS, [.30, 0], [0, 0], .2)
        score.add(STOPS, [.29, 0], [.2, 0], .2)
        score.add(STOPS, [.29, 0], [.1, 0], .2)
        t = score.summary()
        self.assertEqual((t["hits"], t["false_alarms"], t["misses"], t["correct_negatives"]), (3, 1, 1, 1))
        self.assertEqual(t["hits_without_shared_stop"], 2)
        self.assertEqual(t["checkpoints"]["misses"], 3)
        self.assertEqual(t["first_encounter"], dict(n=3, mae_h=8/3, bias_h=0))
        self.assertEqual(t["miss_rate"], .25)

    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.data = Path(work.name)/"data"
        self.archive = Path(work.name)/"benchmarks"

    def snapshot(self, decision, delay, suffix="1", pop=.4, version=("test", "test"), *,
                 departure=START, p6=None):
        rows, predicted = [], []
        for point, offset in STOPS:
            end = departure + (offset+1)*H
            if end-H < decision:
                continue
            rows.append(dict(point_id=point, kind="forecast", source="open-meteo", model="best_match",
                             valid_at=s.iso(end), interval_start=s.iso(end-H), duration_minutes=60,
                             retrieved_at=s.iso(decision), quality="ok", values={"precipitation_mm":1}))
            predicted.append(dict(point=point, region="Norte", end=s.iso(end),
                                  app=dict(pop=pop if not offset else 0, p6=p6)))
        info = collect.save(self.data/f"forecasts-{suffix}.json", "forecasts", rows, [], [], decision, panel=s.STATIONS)
        target = self.archive / decision.strftime("%Y/%m/%d") / (info["sha256"]+".json")
        content = gzip.compress(b"".join(map(collect.encode, predicted)))
        collect.atomic(target.with_suffix(".jsonl.gz"), content)
        collect.atomic(target, collect.encode(dict(schema=1, input=info["sha256"], panel="stations.csv",
                      generated_at=s.iso(decision+delay), decision_at=s.iso(decision),
                      release=version[0], engine=version[1], records=len(predicted), sha256=s.digest(content))))
        return target

    def observe(self, reject=False, *, departure=START, first_mm=0):
        rows = []
        for point, offset in STOPS:
            end = departure + (offset+1)*H
            rows.append(dict(point_id=point, station_id=point[2:], kind="observation", source="INMET",
                             model="automatic", retrieved_at=s.iso(end), valid_at=s.iso(end),
                             interval_start=s.iso(end-H), duration_minutes=60, distance_km=0,
                             elevation_delta_m=0, quality="suspect" if reject and offset else "ok",
                             values={"precipitation_mm":.2 if offset else first_mm}))
        collect.save(self.data/"inmet-01.json", "inmet", rows, [], [], departure+5*H, panel=s.STATIONS)

    def report(self, at=START+5*H+timedelta(minutes=20)):
        report = routes.evaluate(self.data, self.archive, clock=lambda:at)
        self.assertFalse(report["publish_allowed"])
        return report

    def result(self, at=START+5*H+timedelta(minutes=20)):
        report = self.report(at)
        return next(r for r in report["routes"] if r["name"].startswith("Belém"))

    def test_report_without_data(self):
        self.assertIn("Chuva em passagens simuladas", routes.markdown(self.report()))

    def test_previous_snapshot_age_limits(self):
        self.observe()
        self.snapshot(START-12*H-timedelta(seconds=1), H/6)
        self.assertEqual(self.result()["rain"]["missing_forecast"], 1)
        self.snapshot(START-12*H, H/6, "2")
        report = self.report()
        self.assertEqual(report["strict_totals"]["rain"]["complete"], 0)
        self.assertEqual(report["totals"]["rain"]["hits"], 1)
        self.assertEqual(report["expanded"]["totals"]["rain"]["complete"], 0)
        self.snapshot(START-8*H, H/6, "3", pop=.1)
        report = self.report()
        self.assertEqual(report["strict_totals"]["rain"]["complete"], 0)
        self.assertEqual(report["totals"]["rain"]["misses"], 1)
        self.snapshot(START-6*H, H/6, "4")
        report = self.report()
        self.assertEqual(report["strict_totals"]["rain"]["hits"], 1)
        self.assertEqual(report["totals"]["rain"]["hits"], 1)

    def test_fill_only_missing_probability_not_zero(self):
        self.observe()
        self.snapshot(START-8*H, H/6)
        self.snapshot(START-2*H, H/6, "2", pop=None)
        report = self.report()
        self.assertEqual(report["strict_totals"]["rain"]["partial"], 1)
        self.assertEqual(report["totals"]["rain"]["hits"], 1)
        self.assertEqual(report["totals"]["heavy"]["complete"], 0)
        self.snapshot(START-H, H/6, "3", pop=0)
        report = self.report()
        for key in ("totals", "strict_totals"):
            self.assertEqual(report[key]["rain"]["misses"], 1)
            self.assertEqual(report[key]["rain"]["checkpoints"]["brier"], .5)

    def test_incompatible_versions_do_not_fill_holes(self):
        self.observe()
        self.snapshot(START-8*H, H/6, version=("old", "test"))
        self.snapshot(START-7*H, H/6, "2", version=("test", "old"))
        self.snapshot(START-H, H/6, "3", pop=None)
        t = self.result()["rain"]
        self.assertEqual((t["complete"], t["partial"], t["only_missing_forecast"]), (0, 1, 1))

    def test_conflicting_primary_versions_across_networks(self):
        candidates = {}
        for source in ("CEMADEN", "INMET"):
            entry = routes.Snapshot(START-H, START-H/2, ("test", source), {})
            candidates[START, source] = [entry]
        primary, compatible, conflict = routes.select(candidates, START, ("CEMADEN", "INMET"))
        self.assertTrue(conflict)
        self.assertFalse(primary)
        self.assertFalse(compatible)

    def test_previous_run_is_not_retrospectively_reconstructed(self):
        self.observe()
        # A rodada de oito horas já estava atrasada na saída anterior.
        self.snapshot(START-8*H, H/2+timedelta(seconds=1))
        self.assertEqual(self.result()["rain"]["missing_forecast"], 1)
        self.snapshot(START-6*H-H/6, H/6, "2")  # gerada no limite da saída anterior
        self.assertEqual(self.result()["rain"]["missing_forecast"], 1)

    def test_no_time_shift_between_departures(self):
        self.observe()
        self.snapshot(START-2*H, H/6)
        # O lote tem só os horários da primeira saída, embora ainda tenha menos de 12 h.
        t = self.result(START+12*H)["rain"]
        self.assertEqual((t["scheduled"], t["complete"], t["missing_both"]), (2, 1, 1))
        self.assertEqual(t["checkpoints"]["forecasts"], 2)

    def test_prospective_counts_start_at_protocol_boundary(self):
        before = self.report(routes.PROSPECTIVE)
        after = self.report(routes.PROSPECTIVE + routes.STEP + timedelta(seconds=1))
        for old, new, design in ((before, after, routes.ROUTES),
                                 (before["expanded"], after["expanded"], routes.EXPANDED)):
            self.assertEqual(old["prospective"]["rain"]["scheduled"], 0)
            self.assertEqual(new["prospective"]["rain"]["scheduled"], len(design))

    def test_station_gaps_age_without_assuming_dry(self):
        self.snapshot(START-8*H, H/6)
        audit = []
        report = routes.evaluate(self.data, self.archive, clock=lambda: START+5*H+H/3, audit=audit)
        stops = [row for row in audit if row["point"] in dict(STOPS) and row["event"] == "rain"]
        self.assertEqual([r["missing"] for r in stops], ["no_report", "pending"])
        self.assertEqual([r["end"] for r in stops], [s.iso(START+H), s.iso(START+5*H)])
        self.assertTrue(all(r["mm"] is None and r["fallback"] and r["age_h"] == 8 for r in stops))
        self.assertEqual((report["counts"]["rain_fallback"], report["counts"]["rain_fallback_pairs"]), (2, 0))
        self.assertEqual(report["totals"]["rain"]["checkpoints"]["n"], 0)
        later = self.report(START+7*H)
        second = next(row for row in later["coverage"]["station"] if row["point"] == STOPS[1][0])
        self.assertEqual(second["missing"], {"no_report": 1})

    def test_coverage_reconciles_by_dimension_and_panel(self):
        self.snapshot(START-8*H, H/6)
        self.observe(reject=True)
        report = self.report()
        self.assertEqual(report["missing_reasons"]["rejected"], 1)
        self.assertEqual(report["counts"]["rain_fallback_pairs"], 1)
        for panel in (report, report["expanded"]):
            totals = panel["totals"]["rain"]["checkpoints"]
            self.assertEqual(sum(panel["missing_reasons"].values()), totals["opportunities"]-totals["observations"])
            for dimension in ("region", "network", "region_network", "station", "daily"):
                rows = panel["coverage"][dimension]
                for key in ("n", "forecasts", "observations", "opportunities"):
                    self.assertEqual(sum(row[key] for row in rows), totals[key], (dimension, key))
                for row in rows:
                    self.assertEqual(sum(row["channels"].values()), row["observations"])
                    self.assertEqual(sum(row["missing"].values()), row["opportunities"]-row["observations"])

    def test_predeparture_freeze(self):
        self.observe()
        self.snapshot(START-2*H, H/6)
        self.snapshot(START-H, H/2, "2", pop=.1)
        self.snapshot(START-H/6, H/6, "3")  # geração exatamente na hora de saída
        self.snapshot(START+H/6, H/6, "4")  # após a saída
        self.assertEqual(self.result(START+5*H)["rain"]["scheduled"], 0)
        t = self.result()
        self.assertEqual((t["rain"]["complete"], t["rain"]["misses"]), (1, 1))
        self.assertEqual(t["heavy"]["complete"], 0)

    def test_replays_and_missing_snapshots(self):
        self.observe()
        target = self.snapshot(START-2*H, H)
        self.assertEqual(self.result()["rain"]["missing_forecast"], 1)
        target.unlink()
        self.assertEqual(self.result()["rain"]["missing_forecast"], 1)
        self.assertFalse(target.exists())

    def test_rejected_gauge_and_corruption(self):
        self.observe(reject=True)
        target = self.snapshot(START-H, H/6)
        self.assertEqual(self.result()["rain"]["missing_observation"], 1)
        target.with_suffix(".jsonl.gz").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.result()

    def test_csv_retains_missing_values_and_recovers_only_new_complete_trips(self):
        self.snapshot(START-8*H, H/6)
        self.observe()
        audit = []
        report = routes.evaluate(self.data, self.archive, clock=lambda: START+5*H+H/3, audit=audit)
        recovered = report["recovered"]["rain"]
        self.assertEqual((recovered["complete"], recovered["hits"]), (1, 1))
        rows = list(csv.DictReader(StringIO(routes.audit_csv(audit).decode())))
        self.assertEqual(len(rows), len(audit))
        bel = [r for r in rows if r["point"] == STOPS[0][0]]
        self.assertEqual({r["event"] for r in bel}, {"rain", "heavy"})
        by_event = {r["event"]:r for r in bel}
        self.assertEqual(float(by_event["rain"]["mm"]), 0)
        self.assertEqual(by_event["rain"]["fallback"], "True")
        self.assertEqual(by_event["heavy"]["probability"], "")
        self.assertTrue(any(not r["mm"] and r["missing"] for r in rows))
        self.snapshot(START-H, H/6, "2")
        self.assertEqual(self.report()["recovered"]["rain"]["complete"], 0)

    def test_wrong_station_cannot_provide_a_measurement(self):
        from .science.archive import Observation
        site = {"inmet_id": "A001", "wmo_id": "00100"}
        t = START+H
        obs = {("IN00100", "INMET", t): Observation("A002", "IN00100", t, t,
               {"precipitation_mm": 1}, 0, "", False, False)}
        self.assertEqual(routes.measured(obs, "IN00100", "INMET", t, site), (None, None))

    def test_extra_hours_cover_a_day_with_no_station_hour_repeated(self):
        regular, extra = [], []
        cutoff = START + 30*H
        report = routes.evaluate(self.data, self.archive, clock=lambda: cutoff,
                                 audit=regular, hourly_audit=extra)
        hours = set(range(0, 24, 6))
        for rows, expected in ((regular, hours), (extra, set(range(24))-hours)):
            self.assertEqual({routes.utc(r["departure"]).hour for r in rows}, expected)
            self.assertTrue(all(routes.utc(r["end"]) < cutoff for r in rows))
        for event in routes.EVENTS:
            keys = [(r["point"], r["end"]) for r in regular+extra if r["event"] == event]
            self.assertEqual(len(keys), len(set(keys)))
        for panel in (report, report["expanded"], *report["other_hours"].values()):
            for key in ("scheduled", "complete", "forecast_complete", "observation_complete"):
                self.assertEqual(sum(row["rain"][key] for row in panel["by_departure_hour"]),
                                 panel["totals"]["rain"][key])
                self.assertEqual(sum(row["operational"]["rain"][key] for row in panel["by_departure_hour"]),
                                 panel["operational"]["rain"][key])
            self.assertEqual(sum(row["scheduled"] for row in panel["timeline"] if row["operational"]),
                             panel["operational"]["rain"]["scheduled"])
        # À hora exata do corte ainda está pendente a última rota de seis horas.
        self.assertEqual(report["operational"]["rain"]["scheduled"], 29)

    def test_extra_hours_match_exact_times_and_audit_zero_probability_heavy_miss(self):
        departure = START+2*H
        # Há fotografia às 07h em ponto. Só é válida a partir da saída das 08h.
        self.snapshot(START+.75*H, .25*H, departure=departure, p6=0)
        self.observe(reject=True, departure=departure, first_mm=6)
        extra = []
        report = routes.evaluate(self.data, self.archive, clock=lambda: START+9*H, hourly_audit=extra)
        self.assertEqual(report["totals"]["rain"]["checkpoints"]["forecasts"], 0)
        panel = report["other_hours"]["original"]
        rows = [r for r in extra if r["point"] == STOPS[0][0] and r["event"] == "heavy"]
        self.assertEqual([r["forecast_gap"] for r in rows],
                         ["no_eligible_batch", None, "unavailable_hour"])
        self.assertEqual([r["outcome"] for r in rows], [None, "miss", None])
        self.assertEqual(rows[1]["probability"], 0)
        self.assertEqual(rows[1]["mm"], 6)
        heavy = panel["totals"]["heavy"]
        self.assertEqual((heavy["forecast_complete"], heavy["observation_complete"], heavy["complete"]),
                         (1, 0, 0))
        for row in (heavy["checkpoints"], heavy["partial_checkpoints"]):
            self.assertEqual((row["n"], row["misses"], row["zero_probability"], row["zero_misses"]),
                             (1, 1, 1, 1))
        self.assertEqual(len(panel["heavy_errors"]), 1)
        self.assertTrue(panel["heavy_errors"][0]["partial"])
        self.assertIn("0,00% | 6,00 mm | Perda", routes.markdown(report))
        timeline = panel["timeline"]
        self.assertEqual(timeline[1]["heavy_pairs"], 1)
        self.assertEqual(timeline[1]["missing_observations"]["rejected"], 1)
        self.assertEqual(timeline[0]["heavy_missing_forecasts"]["no_eligible_batch"], timeline[0]["opportunities"])

    def test_no_probabilities_have_no_outcome_or_zero_and_no_shared_denominator(self):
        self.snapshot(START-H, H/6, pop=0, p6=None)
        self.observe(first_mm=6.4)
        report = self.report()
        rain, heavy = (report["totals"][event]["checkpoints"] for event in routes.EVENTS)
        self.assertEqual((rain["n"], rain["zero_misses"]), (2, 2))
        self.assertEqual((heavy["n"], heavy["zero_probability"], heavy["misses"]), (0, 0, 0))
        self.assertFalse(report["heavy_errors"])
        self.assertEqual(report["forecast_gaps"]["heavy"]["missing_probability"], 2)
        for row in report["coverage"]["network"]:
            self.assertEqual(sum(row["missing_heavy_forecast"].values()),
                             row["opportunities"]-row["heavy_forecasts"])
        self.assertIsNone(routes.outcome(None, 6, 6))
        self.assertIsNone(routes.outcome(.8, None, 6))
        self.assertEqual(routes.outcome(.3, 0, 6), "false_alarm")
        self.assertEqual(routes.outcome(.3, 6, 6), "hit")

    def test_hourly_prospective_starts_after_its_own_protocol(self):
        at = routes.OTHER_HOURS_SINCE
        before, after = self.report(at), self.report(at+7*H+timedelta(seconds=1))
        for label, design in (("original", routes.ROUTES), ("expanded", routes.EXPANDED)):
            self.assertEqual(before["other_hours"][label]["prospective"]["rain"]["scheduled"], 0)
            expected = sum(1 for _, stops in design for h in range(1, 6) if h+stops[-1][1]+1 <= 7)
            self.assertEqual(after["other_hours"][label]["prospective"]["rain"]["scheduled"], expected)
