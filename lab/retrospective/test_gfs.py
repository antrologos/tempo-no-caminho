"""Validação sem acesso à rede nem dependências opcionais de armazenamento."""
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import numpy as np

from . import gfs


class GfsTest(unittest.TestCase):
    def test_calendar_and_grid(self):
        times = gfs.dates(date(2024, 1, 1), date(2026, 11, 30))
        self.assertEqual(times.shape, (153,))
        self.assertEqual(str(times[-1]), "2026-11-30T00")
        self.assertTrue(np.all(np.diff(times) == np.timedelta64(168, "h")))
        y, x = gfs.grid(np.array([-23.55, 4.1]), np.array([-46.63, -61.99]))
        np.testing.assert_array_equal(y, [454, 344])
        np.testing.assert_array_equal(x, [533, 472])

    def test_weekday_and_cycle_include_both_bounds(self):
        start, end = date(2026, 7, 2), date(2026, 11, 26)
        runs = gfs.dates(start, end, weekday=3, cycle=12)
        self.assertEqual(len(runs), 22)
        self.assertEqual(str(runs[0]), "2026-07-02T12")
        self.assertEqual(str(runs[-1]), "2026-11-26T12")
        self.assertTrue(np.all(np.diff(runs) == np.timedelta64(168, "h")))
        np.testing.assert_array_equal(runs, gfs.dates(date(2026, 7, 1), end, 3, 12))
        np.testing.assert_array_equal(gfs.dates(start, end), gfs.dates(start, end, 0, 0))
        self.assertFalse(np.intersect1d(runs, gfs.dates(start, end)).size)
        for weekday, cycle in ((-1, 0), (7, 0), (3, 3), (3, 24)):
            with self.subTest(weekday=weekday, cycle=cycle), self.assertRaises(ValueError):
                gfs.dates(start, end, weekday, cycle)
        with self.assertRaises(ValueError):
            gfs.dates(start, start, weekday=0)

    def test_calendar_respects_cycle_and_weekday(self):
        start, end = date(2026, 7, 1), date(2026, 7, 31)
        runs = gfs.dates(start, end, 3, 12)
        with TemporaryDirectory() as tmp:
            path = Path(tmp, "result.json")
            path.write_text(json.dumps({"gfs": {"dates": ["2026-07-02T12", "2026-07-30T12"]}}),
                            encoding="utf-8")
            np.testing.assert_array_equal(gfs.calendar(path, runs), runs[[0, -1]])
            for weekday, cycle in ((0, 12), (3, 0), (0, 0)):
                with self.subTest(weekday=weekday, cycle=cycle), self.assertRaises(ValueError):
                    gfs.calendar(path, gfs.dates(start, end, weekday, cycle))

    def test_hourly_rate_paired_positions_and_missing(self):
        # A taxa de +0 deve ficar fora da amostra. A de +2 vale por uma hora.
        flux = np.zeros((2, 105, 2, 3), dtype=np.float32)
        flux[1, 0] = 99
        flux[1, 1, 0, 2] = 1 / 3600
        flux[1, 2, 0, 2] = 3 / 3600
        flux[1, 104, 1, 0] = 12 / 3600
        flux[1, 3, 1, 0] = np.nan
        rate = SimpleNamespace(vindex=flux)
        mm = gfs.hourly(rate, 1, np.array([0, 1]), np.array([2, 0]))
        self.assertEqual(mm.shape, (2, 104))
        np.testing.assert_allclose(mm[0, :3], [1, 3, 0])
        self.assertTrue(np.isnan(mm[1, 2]))
        self.assertAlmostEqual(mm[1, -1], 12, places=5)
        flux[1, 2, 0, 2] = -1
        with self.assertRaises(ValueError):
            gfs.hourly(rate, 1, np.array([0]), np.array([2]))

    def test_station_file_and_output(self):
        with TemporaryDirectory() as tmp:
            csv = Path(tmp, "stations.csv")
            out = Path(tmp, "sample.npz")
            csv.write_text("station,lat,lon\nA1,-23.55,-46.63\n", encoding="utf-8")
            sites = gfs.stations(csv)
            times = np.array(["2024-01-01T00"], dtype="datetime64[h]")
            mm = np.zeros((1, 1, 104), dtype=np.float32)
            gfs.save(out, sites, times, mm, "test-snapshot")
            with np.load(out, allow_pickle=False) as result:
                self.assertEqual(result["snapshot_id"], "test-snapshot")
                self.assertEqual(result["station"].tolist(), ["A1"])
                self.assertEqual(result["grid_lat"].tolist(), [-23.5])
                self.assertEqual(result["grid_lon"].tolist(), [-46.75])
                np.testing.assert_array_equal(result["lead_hour"], np.arange(1, 105))
                np.testing.assert_array_equal(result["init_time"], times)
                np.testing.assert_array_equal(result["rain_mm"], mm)
            for row in ("A1,1,1", "A2,nan,0", "A2,91,0", "A2,0,-181"):
                csv.write_text(f"station,lat,lon\nA1,1,1\n{row}\n", encoding="utf-8")
                with self.subTest(row=row), self.assertRaises(ValueError):
                    gfs.stations(csv)

    def test_cache_separates_runs_snapshots_and_cells(self):
        with TemporaryDirectory() as tmp:
            times = np.array(["2024-01-01T00", "2024-01-08T00"], dtype="datetime64[h]")
            y = np.array([0, 1])
            x = np.array([1, 0])
            rate = SimpleNamespace(vindex=np.ones((2, 105, 2, 2), dtype=np.float32) / 3600)
            rate.vindex[1] *= 2
            online = gfs.series(times, y, x, "A", Path(tmp), rate, [0, 1])
            offline = gfs.series(times, y, x, "A", Path(tmp))
            np.testing.assert_array_equal(online, offline)
            np.testing.assert_allclose(offline[:, 0, 0], [1, 2])
            with self.assertRaises(ValueError):
                gfs.series(times, y, x, "B", Path(tmp))
            with self.assertRaises(ValueError):
                gfs.series(times, y[::-1], x, "A", Path(tmp))

    def test_check_axes_times_and_units_before_reading(self):
        class Axis:
            def __init__(self, values, units):
                self.values = values
                self.attrs = {"units": units}

            def __getitem__(self, key):
                return self.values[key]

        times = np.array(["2024-01-01T00", "2024-01-08T00"], dtype="datetime64[h]")
        epoch = times[0].astype("datetime64[s]").astype(int)
        rate = SimpleNamespace(
            metadata=SimpleNamespace(dimension_names=("init_time", "lead_time", "latitude",
                                                       "longitude")),
            attrs={"units": "kg m-2 s-1", "step_type": "avg"})
        group = {
            "precipitation_surface": rate,
            "latitude": 90 - np.arange(721) / 4,
            "longitude": np.arange(1440) / 4 - 180,
            "init_time": Axis(epoch + np.arange(29)*21600, "seconds since 1970-01-01"),
            "lead_time": Axis(np.arange(105)*3600, "seconds"),
        }
        np.testing.assert_array_equal(gfs.validate(group, times), [0, 28])
        with self.assertRaises(ValueError):
            gfs.validate(group, times + np.timedelta64(1, "h"))
        rate.attrs["step_type"] = "accum"
        with self.assertRaises(ValueError):
            gfs.validate(group, times)
        rate.attrs["step_type"] = "avg"
        group["lead_time"].values[2] += 1
        with self.assertRaises(ValueError):
            gfs.validate(group, times)

    def test_result_calendar(self):
        times = gfs.dates(date(2023, 12, 31), date(2024, 1, 19))
        first, third = "2024-01-01T00", "2024-01-15T00"
        with TemporaryDirectory() as tmp:
            path = Path(tmp, "result.json")
            path.write_text(json.dumps({"gfs": {"dates": [first, third]}}), encoding="utf-8")
            np.testing.assert_array_equal(gfs.calendar(path, times), times[[0, 2]])
            for invalid in ([], [third, first], [first, first], ["2024-01-02T00"],
                            ["2024-01-22T00"], ["2024-01-01T01"], [0], first, None):
                path.write_text(json.dumps({"gfs": {"dates": invalid}}), encoding="utf-8")
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    gfs.calendar(path, times)
