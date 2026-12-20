"""Ensaios sintéticos do sinal espacial e da verificação posterior, sem rede."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from . import nowcast, pulse, pulse_replay
from .collect import HOUR, encode
from .goes_check import FIRST
from .short_storm_reference import MARGIN

DECISION = FIRST - MARGIN
MIN = HOUR / 60
POINT = "A"


def cell(km=None, rate=.4):
    grid = np.zeros((101, 101))
    if km is not None:
        # Uma mancha centrada a leste. A borda mais próxima fica 2 km antes do centro.
        c = 50 + km//2
        grid[49:52, c-1:c+2] = rate
    return grid


def frames(*grids, age=5, gap=10):
    return [(DECISION - i*MIN, {POINT: grid})
            for i, grid in zip((age+2*gap, age+gap, age), grids)]


class PulseTests(unittest.TestCase):
    def test_archived_comparisons_share_samples_and_count_missing_signals(self):
        report = json.loads(Path(__file__).with_name("pulse_results.json").read_bytes())
        previous = json.loads(Path(__file__).with_name("short_storm_results.json").read_bytes())
        self.assertEqual(report["original"]["archive_sha256"], previous["archive_sha256"])
        self.assertEqual(report["model"], pulse.MODEL)
        for name in ("original", "early"):
            block = report[name]
            isolated = block["scores"]["rain"]["isolated"]
            self.assertEqual(len(block["isolated"]), isolated["events_without_signal"]
                             + isolated["candidate"]["hits"] + isolated["candidate"]["misses"])
            for groups in block["scores"].values():
                self.assertEqual(groups["all"]["closed"], block["cycles"] * report["sites"])
                for group in groups.values():
                    for method in pulse.METHODS:
                        self.assertEqual(sum(group[method].values()), group["pairs"])
                    for metric in ("hits", "false"):
                        self.assertLessEqual(group["persistence"][metric], group["candidate"][metric])
                        self.assertLessEqual(group["candidate"][metric], group["nearby"][metric])

    def test_closing_stationary_and_appearing_cores(self):
        closing = pulse.forecast([cell(18), cell(16), cell(14)])
        self.assertEqual(closing["rain"]["km"], [16, 14, 12])
        self.assertTrue(closing["rain"]["candidate"])
        self.assertFalse(closing["rain"]["persistence"])
        self.assertFalse(closing["heavy"]["candidate"])
        for km in ((14, 14, 14), (12, 14, 14), (18, 10, 14), (16, 16, 14)):
            result = pulse.forecast([cell(x) for x in km])
            self.assertTrue(result["rain"]["nearby"])
            self.assertFalse(result["rain"]["candidate"])
        appearing = pulse.forecast([cell(), cell(), cell(8, 12.)])
        self.assertEqual(appearing["heavy"]["km"], [None, None, 6])
        self.assertTrue(appearing["heavy"]["candidate"])
        distant = pulse.forecast([cell(22), cell(20), cell(16)])
        self.assertFalse(distant["rain"]["nearby"])

    def test_heavy_inside_stationary_drizzle_and_sparse_pixels(self):
        grids = [cell(x, 12.) + .4 for x in (18, 16, 14)]
        for grid in grids:
            grid[50, 50] = 0.
        result = pulse.forecast(grids)
        for name in pulse.LEVELS:
            self.assertTrue(result[name]["candidate"])
            self.assertFalse(result[name]["persistence"])
        pixel = cell()
        pixel[50, 51] = 100.
        result = pulse.forecast([cell(), cell(), pixel])
        self.assertFalse(result["rain"]["nearby"])
        self.assertFalse(result["silent"])
        pixel[50, 50] = .2
        self.assertTrue(pulse.forecast([cell(), cell(), pixel])["rain"]["candidate"])

    def test_absence_quality_timing_and_missing_points(self):
        blank = cell()
        masked = np.ma.array(cell(), mask=False)
        masked.mask[50, 49] = True
        for bad in (masked, cell()[:75], None, cell(4, np.nan), cell(6, -1), cell(8, 501)):
            self.assertIsNone(pulse.forecast([bad, blank, blank]))
        grids = [cell(), cell(), cell()]
        for scans in ([], None, frames(*grids)[:2], frames(*grids, age=-1),
                      frames(*grids, age=21), frames(*grids, gap=8), frames(*grids, gap=12)):
            self.assertIsNone(pulse.issue(scans, [POINT], DECISION)["rows"][POINT])
        valid = pulse.issue(frames(*grids), [POINT, "B"], DECISION)
        self.assertIsNone(valid["rows"]["B"])
        self.assertTrue(valid["rows"][POINT]["silent"])

    def test_public_issue_score_and_markdown_contract(self):
        report = pulse.window()
        signal = pulse.issue(frames(cell(), cell(), cell(10, 12.)), [POINT], DECISION)
        self.assertEqual(signal["model"], pulse.MODEL)
        row = json.loads(encode(signal))["rows"][POINT]
        for previous, observed, following in ((0., .2, 0.), (.1, 6., .1), (0., 0., 0.),
                                              (.2, .2, None), (0., .2, .2), (None, .2, 0.),
                                              (0., .2, None), (0., None, 0.)):
            pulse.add(report, row, previous, observed, following)
        pulse.add(report, None, 0., 6., 0.)
        rain = report["rain"]
        self.assertEqual((rain["all"]["pairs"], rain["all"]["measured"]), (7, 8))
        self.assertEqual(rain["all"]["events_without_signal"], 1)
        self.assertEqual(rain["onset"]["pairs"], 5)
        self.assertEqual(rain["continued"]["pairs"], 1)
        self.assertEqual(rain["missing_previous"]["pairs"], 1)
        self.assertEqual(rain["missing_following"]["pairs"], 1)
        isolated = rain["isolated"]
        self.assertEqual(isolated["pairs"], 3)
        self.assertEqual(isolated["candidate"], dict(hits=2, misses=0, false=1, correct_dry=0))
        self.assertEqual(isolated["persistence"]["misses"], 2)
        self.assertEqual(report["heavy"]["isolated"]["candidate"]["false"], 2)
        self.assertIn(pulse.MODEL, "\n".join(pulse.markdown(json.loads(encode(report)))))
        self.assertIn("—", "\n".join(pulse.markdown(pulse.window())))

    def test_issued_without_gauges_then_verified_from_disjoint_hours(self):
        scans = frames(cell(), cell(), cell())
        with patch.object(pulse_replay, "local_frames", return_value=scans), \
                patch.object(pulse_replay.shadow, "SITES", {POINT: {}}), \
                patch.object(pulse_replay.shadow, "observation", side_effect=[0., .2, 0.]) as obs:
            simulation = pulse_replay.simulate(None, FIRST, 1)
            obs.assert_not_called()
            result = pulse_replay.verify(simulation, {})
            self.assertEqual([call.args[2] for call in obs.call_args_list],
                             [FIRST, FIRST+HOUR, FIRST+2*HOUR])
            self.assertEqual(result["scores"]["rain"]["isolated"]["silent_events"], 1)
            self.assertEqual(len(result["isolated"]), 1)

    def test_sealed_hour_requires_following_window_and_version(self):
        point = next(iter(nowcast.shadow.SITES))

        def goes(decision, points):
            return [(t, {point: g[POINT]}) for t, g in frames(cell(18), cell(16), cell(14))]

        def observation(obs, name, end):
            if name == point:
                return .2 if end == FIRST + HOUR else 0.
            return None

        with TemporaryDirectory() as tmp, patch.object(nowcast.shadow, "records",
                return_value=(None, None, {})), patch.object(nowcast.shadow, "observation",
                                                           side_effect=observation):
            folder = Path(tmp)
            for offset in (0, 15):
                self.assertEqual(nowcast.issue(folder, folder, clock=lambda: DECISION+offset*MIN,
                                               fetch=lambda: b"", goes=goes, radar=None), "issued")
            path = nowcast.filename(folder, FIRST)
            record, _ = nowcast.shadow.unseal(path)
            quarter, _ = nowcast.shadow.unseal(nowcast.filename(folder, FIRST+15*MIN))
            self.assertNotIn("pulse", quarter)
            self.assertTrue(record["pulse"]["rows"][point]["rain"]["candidate"])
            early = nowcast.report(folder, FIRST+119*MIN, folder)
            self.assertEqual(early["pulse"]["rain"]["all"]["closed"], 0)
            report = nowcast.report(folder, FIRST+2*HOUR, folder)
            self.assertEqual(report["pulse"]["rain"]["isolated"]["candidate"]["hits"], 1)
            self.assertEqual(report["pulse"]["rain"]["isolated"]["persistence"]["misses"], 1)
            self.assertIn(pulse.MODEL, nowcast.markdown(report))
            del record["pulse"]
            path.unlink()
            nowcast.shadow.seal(path, record)
            legacy = nowcast.report(folder, FIRST+2*HOUR, folder)
            self.assertEqual(legacy["pulse"]["rain"]["all"]["closed"], 0)
