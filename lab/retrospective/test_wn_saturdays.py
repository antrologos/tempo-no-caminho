"""Reserva das 06 UTC. Testes sintéticos sem consulta a dados externos."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock, patch

import numpy as np

from . import gfs, wn_annual, wn_series as series


class SaturdayTests(TestCase):
    def test_exact_gfs_cycles_and_leads(self):
        cycles = gfs.dates(date(2026, 7, 4), date(2026, 11, 28), weekday=5, cycle=6)
        pairs = ((12, 48), (18, 57), (30, 69), (39, 78))
        schedule = list(series.saturday_calendar())
        self.assertEqual(len(cycles), 22)
        self.assertEqual(schedule, [(t, h) for i, t in enumerate(cycles) for h in pairs[i % 4]])
        self.assertEqual(schedule[0], (np.datetime64("2026-07-04T06"), 12))
        self.assertEqual(schedule[-1], (np.datetime64("2026-11-28T06"), 57))

    def test_valid_times_are_reserved_and_all_within_november_cutoff(self):
        def targets(schedule):
            return {t + np.timedelta64(h, "h") for t, h in schedule}

        times = targets(series.saturday_calendar())
        self.assertEqual(len(times), 44)
        self.assertEqual(max(times), np.datetime64("2026-11-30T15"))
        self.assertLess(max(times), series.CUTOFF)
        self.assertTrue(times.isdisjoint(targets(wn_annual.calendar())))
        self.assertTrue(times.isdisjoint(targets(series.calendar())))
        self.assertTrue(times.isdisjoint(targets(series.fresh_calendar())))
        pilot = ((np.datetime64("2026-01-05T00") + np.timedelta64(168*i, "h"), series.wn3.LEAD)
                 for i in series.wn3.WEEKS)
        self.assertTrue(times.isdisjoint(targets(pilot)))

    def test_conflicting_schedules_are_rejected_before_access(self):
        with self.assertRaises(ValueError):
            series.collect(None, None, None, fresh=True, saturdays=True)

    def test_incomplete_cache_does_not_publish_a_partial_panel(self):
        plan = tuple(series.saturday_calendar())[:2]
        with TemporaryDirectory() as tmp, patch.object(series, "saturday_calendar", return_value=plan):
            cache = Path(tmp)
            stations = cache / "stations.csv"
            stations.write_text("station,lat,lon\nA1,-12.1,-46.1\n", encoding="utf-8")
            present = cache / "mean.npy"
            np.save(present, np.zeros(1, np.float32))
            files = [[present, present], [present, cache / "missing.npy"]]
            output = cache / "wn.npz"
            with patch.object(series, "cache_paths", side_effect=files), \
                 self.assertRaisesRegex(ValueError, "Reserva incompleta"):
                series.collect(stations, cache, output, offline=True, saturdays=True)
            self.assertFalse(output.exists())

    def test_distinct_budget_and_identical_offline_replay(self):
        plan = tuple(series.saturday_calendar())[-2:]
        t = plan[0][0]
        sites = np.array(["A1"]), np.array([-12.1]), np.array([-46.1])
        source = SimpleNamespace(store=None)
        with TemporaryDirectory() as tmp, patch.object(series.wn3, "stations", return_value=sites), \
             patch.object(series, "saturday_calendar", return_value=plan), \
             patch.object(series, "open_archive", return_value=(source, {t: 42}, (0, 5))) as archive, \
             patch.object(series, "fetch", new_callable=AsyncMock) as fetch, \
             patch.object(series, "decode_prefix", return_value=np.zeros(1, np.float32)):
            cache = Path(tmp)
            output = cache / "wn.npz"
            series.collect(None, cache, output, saturdays=True)
            self.assertCountEqual([call.args[1] for call in fetch.await_args_list],
                                  [f"precipitation_surface/c/42/{stat}/{h-1}/0/0"
                                   for _, h in plan for stat in (0, 5)])
            for call in fetch.await_args_list:
                self.assertEqual(call.args[2], [1_320_000_000])
                self.assertEqual(call.args[3].name, "remaining-06Z")
            replay = cache / "replay.npz"
            series.collect(None, cache, replay, offline=True, saturdays=True)
            archive.assert_called_once_with(plan)
            self.assertEqual(fetch.await_count, 4)
            self.assertEqual(output.read_bytes(), replay.read_bytes())
            with np.load(replay, allow_pickle=False) as saved:
                np.testing.assert_array_equal(saved["init_time"], [t, t])
                np.testing.assert_array_equal(saved["lead_hour"], [18, 57])
                self.assertEqual(saved["snapshot_id"].item(), series.SNAPSHOT)
                self.assertEqual(saved["attribution"].item(), series.wn3.CREDIT)
