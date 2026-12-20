"""Auditoria dos volumes do WeatherNext 3, sem rede ou simulação de previsões."""
from datetime import datetime
import json
from unittest import TestCase
from unittest.mock import patch

from . import collect, operational as op, sources as s, test_extremes as fixtures
from . import wn_reference as wn

END, H = fixtures.END, fixtures.H


class ReferenceTests(TestCase):
    def setUp(self):
        self.fx = fixtures.ExtremeTests()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)

    def history(self, p50, *, mean=None, delay=H, values=None, **changes):
        row = self.fx.sample(END+delay, s.WN3, dict(p50_mm=p50, precipitation_mm=mean, **(values or {})))
        row["kind"] = "hindcast"
        row.update(changes)
        collect.save(self.fx.data/f"hindcasts-{delay.seconds}.json", "hindcasts", [row], [], [],
                     END+delay, panel=s.STATIONS)

    def report(self, cut=END+3*H):
        with patch.object(op, "run_js", side_effect=AssertionError), \
             patch.object(op, "snapshot", side_effect=AssertionError):
            r = wn.report(self.fx.data, cut)
        json.dumps(r, allow_nan=False)
        self.assertEqual(r["status"], "retrospective_only")
        self.assertFalse(r["publish_allowed"])
        return r

    def test_exact_thresholds_and_distinct_mean(self):
        self.fx.snapshot(1)
        self.fx.observe(6)
        self.history(.2, mean=6)
        r = self.report()
        self.assertEqual((r["selected"], r["measured"], r["common_n"], r["mean_n"]), (1, 1, 1, 1))
        self.assertEqual(r["events"], {"rain": 1, "heavy": 1})
        self.assertEqual(r["coverage"], 1)
        self.assertLess(r["calendar_coverage"], 1)
        scores = r["scores"]
        self.assertEqual(scores["path"]["mae"], 5.5)
        self.assertEqual(scores["point"]["mae"], 5.5)
        self.assertEqual(scores["wn3_p50"]["mae"], 5.8)
        self.assertEqual(scores["wn3_p50"]["rain"]["hits"], 1)
        self.assertEqual(scores["wn3_p50"]["heavy"]["misses"], 1)
        self.assertEqual(scores["wn3_mean"]["heavy"]["hits"], 1)
        self.assertNotIn("brier", json.dumps(scores))
        text = wn.markdown(r)
        self.assertIn("retrospectiva", text)
        self.assertIn("P50", text)
        self.assertIn("média", text)

    def test_zero_is_valid_and_first_eligible_snapshot_is_fixed(self):
        self.fx.snapshot(0, ahead=7)
        self.fx.snapshot(0)
        self.fx.observe(0)
        self.history(9, delay=H/2)
        self.history(0, delay=H)
        self.history(0, mean=10, delay=2*H)
        r = self.report()
        self.assertEqual(r["common_n"], 1)
        self.assertEqual(r["mean_n"], 0)
        self.assertNotIn("wn3_mean", r["scores"])
        self.assertEqual(r["scores"]["wn3_p50"]["mae"], 0)
        self.assertEqual(r["scores"]["path"]["rain"]["false_alarms"], 1)
        self.assertEqual(r["scores"]["wn3_p50"]["rain"]["correct_negatives"], 1)
        self.assertEqual(r["counts"]["earlier_releases"], 1)

    def test_unavailable_and_inconsistent_quantiles_do_not_become_zeros(self):
        self.fx.snapshot(.5)
        self.fx.observe(6)
        self.history(2, values={"p10_mm": 3, "p90_mm": 9})
        self.history(None, mean=2, delay=2*H)
        r = self.report()
        self.assertEqual((r["measured"], r["common_n"]), (1, 0))
        self.assertEqual(r["missing"]["wn3_p50"], 1)
        self.assertEqual(r["events_outside_common"]["heavy"], 1)
        self.assertIsNone(r["scores"]["wn3_p50"]["mae"])
        self.assertIn("sem pares completos", wn.markdown(r))

    def test_exact_hour_and_strict_cutoff(self):
        self.fx.snapshot(0)
        self.fx.observe(.2)
        self.history(.5, duration_minutes=30)
        self.history(.8, delay=2*H)
        self.assertEqual(self.report(END+2*H)["common_n"], 0)
        self.assertEqual(self.report()["common_n"], 1)
        with self.assertRaises(ValueError):
            self.report(datetime(2026, 12, 20))

    def test_without_timely_snapshot(self):
        self.fx.snapshot(.2, delay=H)
        self.history(.5)
        self.fx.observe(.2)
        r = self.report()
        self.assertEqual((r["selected"], r["without_snapshot"]), (0, 1))
        self.assertEqual(r["events_without_snapshot"]["rain"], 1)
        self.assertIsNone(r["coverage"])

    def test_rejected_instrument(self):
        self.history(.5)
        self.fx.snapshot(.2, ahead=6)
        self.fx.observe(7, quality="suspect")
        r = self.report()
        self.assertEqual((r["selected"], r["unmeasured"], r["common_n"]), (1, 1, 0))

    def test_other_point_does_not_pair_and_corrupted_coordinates_fail(self):
        self.fx.snapshot(.3)
        self.fx.observe(.5)
        other = next(p for p in s.read_panel(s.STATIONS) if p["point_id"] != fixtures.POINT)
        self.history(.2, point_id=other["point_id"])
        self.assertEqual(self.report()["common_n"], 0)
        self.history(.5, delay=2*H, latitude=87.)
        with self.assertRaisesRegex(ValueError, "WeatherNext"):
            self.report()

    def test_absent_snapshot_is_never_recreated(self):
        target = self.fx.snapshot(.2)
        self.history(.5)
        self.fx.observe(1)
        target.unlink()
        r = self.report()
        self.assertEqual(r["counts"]["no_snapshot"], 1)
        self.assertFalse(target.exists())
        self.assertEqual(r["common_n"], 0)
