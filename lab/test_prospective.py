"""Ensaio prospectivo. Sem rede, chaves nem dados reais de previsão."""
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from . import prospective as p, sources as s

NOW = datetime(2026, 12, 20, 23, 40, tzinfo=s.UTC)
HOUR = p.HOUR
END = NOW.replace(minute=0) + 2*HOUR


class Prospective(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name) / "archive"
        self.private = Path(temp.name) / "private"
        sites = p.coverage.panel()
        self.points = [pt for pt in sites.values() if pt["network"] == "INMET"]
        self.obs = {pt["point_id"]: {NOW.replace(minute=0): {"precipitation_mm": 0}} for pt in self.points}
        self.clock = NOW
        self.fake(p, "PRIVATE", self.private)
        self.fake(p.coverage, "readings", lambda *args: self.obs)
        self.fake(s, "now", lambda: self.clock)
        self.calls = []
        self.fake(s, "get", self.get)
        self.ledger(NOW, 100)
        self.ledger(NOW - 24*HOUR, 100)

    def fake(self, obj, name, value):
        change = patch.object(obj, name, value)
        change.start()
        self.addCleanup(change.stop)

    def ledger(self, t, cost):
        path = self.data / t.strftime("%Y/%m/%d/quota.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(p.encode([{"cost": cost, "time": t.timestamp()}]))

    def get(self, url):
        self.calls.append(url)
        args = parse_qs(urlparse(url).query)
        self.assertNotIn("apikey", args)
        self.assertEqual(args["start_date"], ["2026-12-21"])
        self.assertEqual(args["end_date"], ["2026-12-22"])
        hours = [int((END+(i-1)*HOUR).timestamp()) for i in range(48)]
        values = (2, 0, 1, 1, 3, 4) if args["models"] == [s.WN3] else (3,)
        fields = args["hourly"][0].split(",")
        series = {k: [v]*48 for k, v in zip(fields, values)}
        return [dict(location_id=i, latitude=float(lat), longitude=float(lon), utc_offset_seconds=0,
                     hourly_units=dict(time="unixtime", **{k: "mm" for k in fields}),
                     hourly=dict(time=hours, **{k: list(v) for k, v in series.items()}))
                for i, (lat, lon) in enumerate(zip(args["latitude"][0].split(","), args["longitude"][0].split(",")))], "mock", self.clock

    def test_freeze_once_and_pair_exact_end_after_delay(self):
        result = p.freeze(self.data)
        self.assertEqual((result["stations"], result["pairs"]), (5, 120))
        self.assertTrue(self.calls[0].startswith(s.ENSEMBLE))
        self.assertIn("models=best_match", self.calls[1])
        self.assertEqual(self.private.stat().st_mode & 0o777, 0o700)
        for file in self.private.iterdir():
            self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        with self.assertRaises(FileExistsError):
            p.freeze(self.data)
        self.clock = END + HOUR - timedelta(seconds=1)
        self.assertEqual(p.report(self.data)["pending"], 120)
        self.clock += timedelta(seconds=1)
        for series in self.obs.values():
            series[END-HOUR] = {"precipitation_mm": 44}
        self.assertEqual(p.report(self.data)["missing_inmet"], 5)
        for series in self.obs.values():
            series[END] = {"precipitation_mm": 1}
        result = p.report(self.data)
        self.assertEqual(result["paired"], 5)
        self.assertEqual(result["metrics"]["mae_wn3_mean_mm"], 1)
        self.assertEqual(result["metrics"]["mae_best_match_mm"], 2)
        self.assertEqual(result["metrics"]["coverage_p10_p90"], 1)
        self.assertEqual(result["metrics"]["pinball_p10_mm"], .1)
        self.assertEqual(result["metrics"]["pinball_p90_mm"], .3)
        self.assertNotIn("rows", result)
        self.assertEqual(len(self.calls), 2)

    def test_missing_fields_archive_and_rejected(self):
        self.obs.clear()
        for point, value in zip(self.points, (None, True, -1, 501)):
            self.obs[point["point_id"]] = {NOW: {"precipitation_mm": value}}
        self.obs[self.points[-1]["point_id"]] = {NOW: {"precipitation_mm": 0, "from_archive": True}}
        with self.assertRaises(ValueError):
            p.freeze(self.data)
        self.assertFalse(self.calls)

    def test_bad_coordinates_and_no_new_attempt(self):
        def wrong(url):
            items, sha, at = self.get(url)
            items[0]["latitude"] = 89
            return items, sha, at
        self.fake(s, "get", wrong)
        with self.assertRaises(ValueError):
            p.freeze(self.data)
        with self.assertRaises(FileExistsError):
            p.freeze(self.data)
        self.assertEqual(len(self.calls), 1)

    def test_missing_or_crossed_quantiles_are_excluded(self):
        def broken(url):
            items, sha, at = self.get(url)
            if url.startswith(s.ENSEMBLE):
                items[0]["hourly"]["precipitation_p90"][1:3] = [None, 0]
            return items, sha, at
        self.fake(s, "get", broken)
        self.assertEqual(p.freeze(self.data)["pairs"], 118)

    def test_crossing_hour_during_download(self):
        def late(url):
            self.clock = END-HOUR
            return self.get(url)
        self.fake(s, "get", late)
        self.assertEqual(p.freeze(self.data)["pairs"], 115)

    def test_quotas_roll_across_midnight(self):
        self.ledger(NOW-24*HOUR+timedelta(seconds=1), 6800)
        with self.assertRaises(RuntimeError):
            p.freeze(self.data)
        self.ledger(NOW-24*HOUR+timedelta(seconds=1), 0)
        self.ledger(NOW, 446)
        with self.assertRaises(RuntimeError):
            p.freeze(self.data)
        self.assertFalse(self.calls)

    def test_insecure_or_tampered_archive_is_rejected(self):
        self.private.mkdir()
        self.private.chmod(0o755)
        with self.assertRaises(PermissionError):
            p.freeze(self.data)
        self.private.chmod(0o700)
        p.freeze(self.data)
        forecast = self.private / "forecast.json"
        record = p.load(forecast)
        record["rows"][0]["best"] = 777
        forecast.write_bytes(p.encode(record))
        with self.assertRaises(ValueError):
            p.report(self.data)

    def test_delay_over_five_minutes_blocks_comparison(self):
        def slow(url):
            if url.startswith(s.OM):
                self.clock += timedelta(minutes=5, seconds=1)
            return self.get(url)
        self.fake(s, "get", slow)
        with self.assertRaises(ValueError):
            p.freeze(self.data)
        self.assertFalse((self.private / "forecast.json").exists())

    def test_shifted_hour_is_not_treated_as_a_match(self):
        def shifted(url):
            items, sha, at = self.get(url)
            items[0]["hourly"]["time"][1] += 3600
            return items, sha, at
        self.fake(s, "get", shifted)
        with self.assertRaises(ValueError):
            p.freeze(self.data)

    def test_single_observed_pair_stays_aggregated(self):
        self.obs.clear()
        self.obs[self.points[0]["point_id"]] = {NOW: {"precipitation_mm": 0}}
        self.assertEqual(p.freeze(self.data)["pairs"], 24)
        self.clock = END + 2*HOUR
        series = next(iter(self.obs.values()))
        series[END] = {"precipitation_mm": 1}
        series[END+HOUR] = {"precipitation_mm": 0, "from_archive": True}
        result = p.report(self.data)
        self.assertEqual((result["paired"], result["missing_inmet"]), (1, 1))
        self.assertNotIn("metrics", result)

    def test_dated_pilot_preserves_the_first_and_enforces_cooldown(self):
        p.freeze(self.data)
        original = (self.private/"forecast.json").read_bytes()
        day = NOW.date().isoformat()
        with self.assertRaises(RuntimeError):
            p.freeze(self.data, day)
        with self.assertRaises(ValueError):
            p.freeze(self.data, "../bad")
        with self.assertRaises(ValueError):
            p.freeze(self.data, "2026-12-21")
        self.assertEqual(len(self.calls), 2)
        self.clock = NOW+25*HOUR
        self.ledger(self.clock, 100)
        self.ledger(self.clock-24*HOUR, 100)
        later = self.clock.date().isoformat()
        next_path = p.directory(self.data, later)
        p.reserve(self.data, next_path, self.clock, later)
        self.assertTrue((next_path/"reservation.json").is_file())
        self.assertEqual(original, (self.private/"forecast.json").read_bytes())
        with self.assertRaises(FileExistsError):
            p.freeze(self.data, later)
        self.assertEqual(len(self.calls), 2)
