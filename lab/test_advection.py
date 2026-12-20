"""Casos sintéticos, sem baixar campos de satélite."""
from datetime import datetime, timedelta, timezone
import json
from unittest import TestCase

import numpy as np

from .advection import forecast

START = datetime(2026, 12, 20, 16, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)
Y, X = np.indices((101, 101))


def storm(dx=2, dy=0, lead=0, step=10):
    def field(i):
        d2 = (X-(44+i*dx))**2 + (Y-(50+i*dy))**2
        return (8*np.exp(-d2/20)).astype(np.float32)
    return [(START+(i*step-lead)*MIN, field(i)) for i in (-2, -1, 0)]


class AdvectionTests(TestCase):
    def check(self, frames, status, start=START):
        result = forecast(frames, start)
        self.assertEqual(result["status"], status, result)
        json.dumps(result, allow_nan=False)
        if status != "ok":
            self.assertIsNone(result["mm"])
        return result

    def test_validation_and_amount(self):
        frames = storm()
        old = frames[-1][1].copy()
        result = self.check(frames, "ok")
        info = result["diagnostics"]
        self.assertAlmostEqual(info["motion"]["speed_kmh"], 24)
        self.assertAlmostEqual(info["mae_mm_h"], 0)
        self.assertGreater(info["persistence_mae_mm_h"], 0)
        # O núcleo varre 12 pixels em uma hora. Integral exata do perfil linear.
        expected = (old[50, 39:50].sum() + .5*(old[50, 38]+old[50, 50]))/12
        self.assertAlmostEqual(result["mm"], expected, places=5)
        self.assertAlmostEqual(result["persistence_mm"], old[50, 50])
        self.assertLess(info["sensitivity_mm"][0], result["mm"])
        self.assertGreater(info["sensitivity_mm"][1], result["mm"])
        np.testing.assert_equal(frames[-1][1], old)

    def test_location_and_clock(self):
        result = self.check(storm(dx=-2, dy=-1), "ok")
        self.assertEqual(result["diagnostics"]["motion"]["north_px"], 1)
        self.assertEqual(result["diagnostics"]["motion"]["east_px"], -2)
        self.assertLess(result["mm"], .5)
        self.assertLess(self.check(storm(lead=60), "ok")["mm"], .5)
        self.check(storm(lead=90), "ok")
        self.check(storm(lead=91), "lead_out_of_range")
        self.check(storm(lead=-1), "lead_out_of_range")
        self.check(storm(), "invalid_time", START+MIN)
        self.check(storm(), "invalid_time", START.replace(tzinfo=None))
        self.check(storm()[::-1], "invalid_time")
        self.check(storm(step=25), "irregular_cadence")
        frames = storm()
        frames[0] = (frames[0][0]+3*MIN, frames[0][1])
        self.check(frames, "irregular_cadence")

    def test_missing_is_not_dry(self):
        self.check([], "frame_count")
        self.assertGreater(self.check(storm()[1:], "frame_count")["persistence_mm"], 0)
        for value in (np.nan, np.inf, -1, 99_999):
            frames = storm()
            frames[-1][1][50, 50] = value
            self.assertIsNone(self.check(frames, "missing_center")["persistence_mm"])
        frames = storm()
        frames[-1][1][:] = np.nan
        frames[-1][1][50, 50] = 0
        self.check(frames, "missing_center")
        frames[-1] = (START, np.ones((101, 100)))
        self.check(frames, "invalid_grid")
        frames = storm()
        frames[1][1][:] = np.nan
        self.check(frames, "sparse_field")
        frames = storm()
        frames[-1][1][:40, :] = np.nan
        self.check(frames, "sparse_validation")

    def test_gap_or_edge_in_backtrace(self):
        frames = storm()
        frames[-1][1][50, 40] = np.nan
        self.check(frames, "missing_path")
        frames = storm()
        frames[-1][1][49, 40] = np.nan  # peso zero no traçado horizontal
        self.check(frames, "ok")
        self.check(storm(dx=8, lead=30), "outside_grid")
        self.assertIsNone(self.check(storm(dx=8), "ok")["diagnostics"]["sensitivity_mm"])

    def test_persistence_when_weak_stationary_or_ambiguous(self):
        self.check(storm(dx=0), "no_motion")
        for rate in (0, .001, 5):
            frames = [(t, np.full_like(v, rate)) for t, v in storm()]
            self.assertAlmostEqual(self.check(frames, "weak_signal")["persistence_mm"], rate)
        frames = [(t, (X%7 == i).astype(float)) for i, (t, _) in enumerate(storm())]
        self.check(frames, "ambiguous_motion")

    def test_hindcast_veto_and_speed(self):
        self.check(storm(dx=11), "excess_speed")
        frames = storm()
        frames[-1] = (START, frames[1][1].copy())
        self.check(frames, "failed_validation")
        frames = storm()
        frames[-1] = (START, frames[0][1].copy())
        self.check(frames, "failed_validation")

    def test_fixed_velocity_from_original_pair(self):
        frames = storm()
        frames[-1] = (START, np.roll(frames[-1][1], 1, axis=1))
        info = self.check(frames, "ok")["diagnostics"]
        self.assertEqual(info["motion"]["east_px"], 2)
        self.assertEqual(info["check_motion"]["east_px"], 3)
        frames[-1] = (START, np.roll(frames[-1][1], 1, axis=1))
        self.check(frames, "unstable_motion")

    def test_subpixel_and_no_false_dry_from_nan(self):
        info = self.check(storm(dx=1.5), "ok")["diagnostics"]
        self.assertAlmostEqual(info["motion"]["east_px"], 1.5, places=2)
        frames = storm()
        masked = np.ma.array(frames[-1][1], mask=(Y == 50) & (X == 50))
        frames[-1] = (START, masked)
        self.check(frames, "missing_center")

    def test_remote_gain_cannot_override_local_failure(self):
        quiet_cell = np.exp(-((X-50)**2 + (Y-50)**2)/4)
        frames = [(t, np.roll(a, -10, axis=1)+quiet_cell) for t, a in storm()]
        info = self.check(frames, "failed_local_validation")["diagnostics"]
        self.assertLess(info["mae_mm_h"], info["persistence_mae_mm_h"])
        self.assertGreater(info["local_mae_mm_h"], info["local_persistence_mae_mm_h"])

    def test_sparse_local_or_bad_prior_field(self):
        frames = storm()
        frames[1][1][50, 48] = np.nan
        self.check(frames, "sparse_local_validation")
        frames = storm()
        frames[0] = (frames[0][0], np.ones(101))
        self.assertGreater(self.check(frames, "invalid_grid")["persistence_mm"], 0)
        frames = storm()
        frames[0][1][:] = 0
        self.check(frames, "poor_match")

    def test_uneven_clock_and_dry_path(self):
        frames = storm()
        frames[0] = (frames[0][0]-30*timedelta(seconds=1), frames[0][1])
        self.check(frames, "ok")
        frames[0] = (frames[1][0], frames[0][1])
        self.check(frames, "invalid_time")
        frames = [(t, np.where(a < .1, 0, a)) for t, a in storm(dx=-2, lead=60)]
        self.assertEqual(self.check(frames, "ok")["mm"], 0.)
