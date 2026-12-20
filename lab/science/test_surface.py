from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest

from .archive import MODELS
from .surface import Surface, markdown, value


class SurfaceTest(unittest.TestCase):
    def setUp(self):
        self.end = datetime(2026, 12, 20, 15, tzinfo=timezone.utc)
        self.audit = Surface()
        self.frame = {k: dict(temperature_c=20, dew_point_c=20, gust_kmh=x, wind_speed_kmh=x)
                      for k, x in zip(MODELS, (35, 25, 35, 65, 35))}
        self.measured = dict(temperature_c=21, dew_point_c=20, relative_humidity_pct=90,
                             gust_kmh=45, wind_speed_10min_kmh=25)
        self.obs = {("A", "INMET", self.end): SimpleNamespace(
            observed=self.end, values=self.measured, rejected=False, missing=False)}

    def capture(self, minutes, frame):
        self.audit.capture("A", self.end, "Norte", self.end - timedelta(minutes=minutes), frame)

    def results(self):
        records = self.audit.summarize(self.obs)
        self.assertTrue(markdown(records))
        return {x["field"]: x for x in records if x["segment"] == "total"}

    def test_cohort_and_danger(self):
        self.capture(60, self.frame)
        rows = self.results()
        self.assertEqual(rows["temperature_c"]["errors"]["median"]["mae"], 1)
        self.assertEqual(rows["relative_humidity_pct"]["errors"]["median"]["bias"], 10)
        gust = rows["gust_kmh"]
        self.assertEqual(gust["best_equals_ifs"], 1)
        self.assertEqual(gust["alarms"]["45"]["max"]["hits"], 1)
        self.assertEqual(gust["alarms"]["45"]["median"]["misses"], 1)
        self.assertEqual(gust["alarms"]["60"]["max"]["false_alarms"], 1)
        self.assertNotIn("max", rows["temperature_c"]["errors"])

    def test_latest_missing_does_not_revert(self):
        self.capture(120, self.frame)
        self.capture(60, dict(self.frame, gfs_seamless={}))
        self.capture(150, self.frame)
        row = self.results()["temperature_c"]
        self.assertEqual((row["opportunities"], row["complete_forecasts"], row["measured"], row["paired"]),
                         (1, 0, 1, 0))

    def test_different_windows_and_qc(self):
        self.capture(60, self.frame)
        self.capture(10, {})
        self.capture(1, self.frame)
        self.capture(0, {})
        rows = self.results()
        self.assertEqual(rows["temperature_c"]["paired"], 1)
        self.assertEqual(rows["wind_speed_kmh"]["paired"], 0)
        self.assertEqual(rows["gust_kmh"]["paired"], 1)
        self.measured["gust_kmh"] = None
        self.assertEqual(self.results()["gust_kmh"]["paired"], 0)
        next(iter(self.obs.values())).rejected = True
        self.assertEqual(self.results()["temperature_c"]["paired"], 0)

    def test_units(self):
        self.assertIsNone(value({"temperature_c": 10, "dew_point_c": 11}, "relative_humidity_pct", True))
        self.assertIsNone(value({"relative_humidity_pct": 101}, "relative_humidity_pct", False))
        self.assertEqual(value({"relative_humidity_pct": 0}, "relative_humidity_pct", False), 0)
        self.assertIsNone(value({"wind_speed_kmh": 5}, "wind_speed_kmh", False))
