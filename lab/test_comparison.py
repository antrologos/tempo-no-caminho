"""Comparações privadas. Os dados, relógios e respostas de rede são simulados."""
from datetime import datetime, timedelta
import gzip
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect, comparison as c, comparison_daypart as day, prospective as pilot, sources as s

H = collect.HOUR
START = datetime(2026, 12, 21, 10, tzinfo=s.UTC)  # 07h locais em São Paulo e Belém
SAVE = START-H
END = START+H


class Comparisons(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)/"data"
        self.patch(pilot, "PRIVATE", self.root.parent/"private")
        self.sites = {p["point_id"]: p for p in s.stations() if p["point_id"] in ("IN81680", "IN86988")}
        self.assertEqual(len(self.sites), 2)
        self.obs = {pid: {END+i*H: {"precipitation_mm": 1} for i in range(12)} for pid in self.sites}
        self.patch(c.coverage, "readings", lambda *a: self.obs)
        self.clock = SAVE+H/10
        self.patch(s, "now", lambda: self.clock)
        self.queries = []
        self.patch(day, "fetch", self.google)
        self.patch(day, "secret_key", lambda: "mock")
        self.patch(day.time, "sleep", self.wait)
        self.patch(day.sys, "stderr", io.StringIO())
        self.rows = [dict(id=pid, end=s.iso(t), wn=[.7, 0, 0, .4, 2, 3], best=2)
                     for pid, seq in self.obs.items() for t in seq]
        self.private()

    def patch(self, obj, field, replacement):
        change = patch.object(obj, field, replacement)
        change.start()
        self.addCleanup(change.stop)

    def wait(self, seconds):
        self.clock += timedelta(seconds=seconds)

    def private(self):
        record = dict(panel=s.digest(s.STATIONS.read_bytes()), rows=self.rows,
                      wn=[s.WN3, s.iso(SAVE), "mock"], best=["best_match", s.iso(SAVE), "mock"])
        seal = dict(sha256=s.digest(collect.encode(record)), at=s.iso(SAVE))
        for k, val in [("forecast", record), ("seal", seal)]:
            target = pilot.directory(self.root)/(k+".json")
            if target.exists():
                target.unlink()
            pilot.create(target, val)

    def operational(self, generated=SAVE+H/12, suffix="a", mm=1.5, core=4):
        at = generated-H/60
        manifest = collect.save(self.root/f"forecasts-{suffix}.json", "forecasts",
                                [dict(point_id=pid, model="best_match", retrieved_at=s.iso(at), quality="ok", valid_at=s.iso(END)) for pid in self.sites], [], [], at, panel=s.STATIONS)
        file = (self.root.parent/"benchmarks"/at.strftime("%Y/%m/%d")/(manifest["sha256"]+".json"))
        rows = [dict(point=pid, region=site["region"], end=s.iso(END+i*H), app=dict(median=mm, core=core))
                for pid, site in self.sites.items() for i in range(12)]
        content = gzip.compress(b"".join(map(collect.encode, rows)))
        meta = dict(panel="stations.csv", release="testing", engine="testing", records=len(rows),
                    decision_at=s.iso(at), generated_at=s.iso(generated), input=manifest["sha256"],
                    schema=1, sha256=s.digest(content))
        collect.atomic(file, collect.encode(meta))
        collect.atomic(file.with_suffix(".jsonl.gz"), content)
        return file

    def google(self, site, secret):
        self.assertEqual(secret, "mock")
        self.queries.append(site["point_id"])
        return dict(forecastDays=[dict(daytimeForecast=dict(
            interval=dict(startTime=s.iso(START), endTime=s.iso(START+12*H)),
            precipitation=dict(qpf=dict(quantity=10, unit="MILLIMETERS"))))])

    def test_common_hours_before_observations_and_no_shift(self):
        self.operational()
        first = c.report(self.root)
        self.assertEqual((first["matched_forecasts"],first["pending"]), (24, 24))
        self.clock = END+H
        after = c.report(self.root)
        self.assertEqual((after["verified"],after["unique_hours"],after["regions"]), (2, 1, 2))
        self.assertFalse(after["publish_allowed"])
        self.assertNotIn("rows", after)
        self.assertEqual(after["volumes"]["app_median"]["mae_mm"], .5)
        self.assertEqual(after["volumes"]["wn3_mean"]["mae_mm"], .3)
        self.assertEqual(after["volumes"]["wn3_p50"]["mae_mm"], .6)
        self.assertEqual(after["volumes"]["best_match"]["mae_mm"], 1)
        self.obs["IN81680"][END] = {"precipitation_mm": 0, "from_archive": True}
        after = c.report(self.root)
        self.assertEqual((after["missing_inmet"],after["verified"],after["volumes"]), (1, 1, {}))
        self.assertFalse(self.queries)

    def test_tamper_and_duplicates(self):
        self.rows.append(self.rows[0])
        self.private()
        with self.assertRaises(ValueError):
            c.report(self.root)
        self.rows.pop()
        self.private()
        self.operational().with_suffix(".jsonl.gz").write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            c.report(self.root)

    def test_no_replay_reconstruction_or_incomplete_core(self):
        self.assertEqual(c.report(self.root)["matched_forecasts"], 0)
        self.assertFalse((self.root.parent/"benchmarks").exists())
        self.operational(generated=SAVE+c.SKEW+timedelta(seconds=1))
        self.clock = START+H
        self.assertEqual(c.report(self.root)["matched_forecasts"], 0)
        self.operational(generated=SAVE+c.SKEW, suffix="b")
        self.assertEqual(c.report(self.root)["matched_forecasts"], 24)
        self.operational(generated=SAVE+H/20, suffix="c", core=3)
        self.assertEqual(c.report(self.root)["matched_forecasts"], 0)

    def test_skip_hour_already_started(self):
        self.rows[0]["end"] = s.iso(SAVE+H)
        self.private()
        with self.assertRaises(ValueError):
            c.report(self.root)

    def test_daily_in_memory_matching_and_no_key_in_plan(self):
        self.operational()
        files = set(self.root.parent.rglob("*"))
        self.assertEqual(day.evaluate(self.root)["planned_requests"], 2)
        self.assertFalse(self.queries)
        result = day.evaluate(self.root, live=True)
        self.assertEqual((result["requests"],result["captured"],result["verified"]), (2, 2, 2))
        self.assertEqual(result["volumes"]["google_qpf"], dict(mae_mm=2, bias_mm=-2))
        self.assertEqual(result["volumes"]["sum_wn3_hourly_means"]["mae_mm"], 3.6)
        self.assertEqual(result["volumes"]["sum_app_hourly_medians"]["mae_mm"], 6)
        self.assertEqual(files, set(self.root.parent.rglob("*")))
        self.assertNotIn("mock", str(result))

    def test_missing_hour_excludes_whole_block_even_if_others_are_dry(self):
        self.operational()
        del self.obs["IN81680"][END]
        result = day.evaluate(self.root, live=True)
        self.assertEqual((result["verified"],result["missing_inmet"],result["volumes"]), (1, 1, {}))

    def test_no_live_request_when_too_late_or_insufficient(self):
        self.operational()
        self.rows.pop()
        self.private()
        self.assertEqual(day.evaluate(self.root, live=True)["planned_requests"], 1)
        self.clock += c.SKEW
        self.assertEqual(day.evaluate(self.root, live=True)["planned_requests"], 0)
        self.assertFalse(self.queries)

    def test_google_daypart_units_times_and_ambiguity(self):
        payload = self.google(self.sites["IN81680"], "mock")
        field = "daytimeForecast"
        self.assertIsNone(day.google_mm(payload, START+H, field))
        self.assertIsNone(day.google_mm(payload, START, "nighttimeForecast"))
        self.assertIsNone(day.google_mm(dict(forecastDays=payload["forecastDays"]*2), START, field))
        qpf = payload["forecastDays"][0][field]["precipitation"]["qpf"]
        qpf["unit"] = "INCHES"
        self.assertIsNone(day.google_mm(payload, START, field))
        qpf["unit"] = "MILLIMETERS"
        for bad in (True, -1, None):
            qpf["quantity"] = bad
            self.assertIsNone(day.google_mm(payload, START, field))
        qpf["quantity"] = 0
        self.assertEqual(day.google_mm(payload, START, field), 0)

    def test_late_wakeup_discards_comparison(self):
        self.operational()
        self.patch(day.time, "sleep", lambda _: self.wait(24*3600))
        result = day.evaluate(self.root, live=True)
        self.assertTrue(result["expired"])
        self.assertNotIn("volumes", result)
