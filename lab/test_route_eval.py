"""Teste sem rede das passagens simuladas e da elegibilidade temporal."""
from datetime import timedelta
import gzip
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

    def snapshot(self, decision, delay, suffix="1", pop=.4):
        rows, predicted = [], []
        for point, offset in STOPS:
            end = START + (offset+1)*H
            if end-H < decision:
                continue
            rows.append(dict(point_id=point, kind="forecast", source="open-meteo", model="best_match",
                             valid_at=s.iso(end), interval_start=s.iso(end-H), duration_minutes=60,
                             retrieved_at=s.iso(decision), quality="ok", values={"precipitation_mm":1}))
            predicted.append(dict(point=point, region="Norte", end=s.iso(end),
                                  app=dict(pop=pop if not offset else 0, p6=None)))
        info = collect.save(self.data/f"forecasts-{suffix}.json", "forecasts", rows, [], [], decision, panel=s.STATIONS)
        target = self.archive / decision.strftime("%Y/%m/%d") / (info["sha256"]+".json")
        content = gzip.compress(b"".join(map(collect.encode, predicted)))
        collect.atomic(target.with_suffix(".jsonl.gz"), content)
        collect.atomic(target, collect.encode(dict(schema=1, input=info["sha256"], panel="stations.csv",
                      generated_at=s.iso(decision+delay), decision_at=s.iso(decision),
                      release="test", engine="test", records=len(predicted), sha256=s.digest(content))))
        return target

    def observe(self, reject=False):
        rows = []
        for point, offset in STOPS:
            end = START + (offset+1)*H
            rows.append(dict(point_id=point, station_id=point[2:], kind="observation", source="INMET",
                             model="automatic", retrieved_at=s.iso(end), valid_at=s.iso(end),
                             interval_start=s.iso(end-H), duration_minutes=60, distance_km=0,
                             elevation_delta_m=0, quality="suspect" if reject and offset else "ok",
                             values={"precipitation_mm":.2 if offset else 0}))
        collect.save(self.data/"inmet-01.json", "inmet", rows, [], [], START+5*H, panel=s.STATIONS)

    def result(self, at=START+5*H+timedelta(minutes=20)):
        report = routes.evaluate(self.data, self.archive, clock=lambda:at)
        self.assertFalse(report["publish_allowed"])
        self.assertIn("Chuva em passagens simuladas", routes.markdown(report))
        return next(r for r in report["routes"] if r["name"].startswith("Belém"))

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
