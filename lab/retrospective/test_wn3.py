"""Testes locais da seleção histórica do WeatherNext 3, sem consultas."""
import asyncio
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock

import numpy as np

from . import wn3

CUTOFF = datetime(2026, 11, 24, 1, tzinfo=timezone.utc)


def fixture(times):
    class Axis:
        def __init__(self, data, units=None):
            self.data = np.asarray(data)
            self.attrs = {"units": units}

        def __getitem__(self, key):
            return self.data[key]

    return {
        "init_time": Axis(times.astype("datetime64[s]").astype("i8"), "seconds since 1970-01-01"),
        "lead_time": Axis(np.arange(1, 361)*3600, "seconds"),
        "statistic": Axis(["mean", "p10", "p25", "p50", "p75", "p90"]),
        "y": Axis(np.arange(-900, 901)/10),
        "x": Axis(np.arange(3600)/10),
        wn3.FIELD: SimpleNamespace(
            metadata=SimpleNamespace(dimension_names=("init_time", "statistic", "lead_time", "y", "x")),
            attrs={"units": "kg m-2 s-1", "step_type": "avg"}, chunks=(1, 1, 1, 1801, 3600)),
    }


class WeatherNextTests(TestCase):
    def test_fixed_mondays_and_historical_cutoff(self):
        times = wn3.dates(CUTOFF)
        self.assertEqual(len(times), 12)
        self.assertEqual(str(times[0]), "2026-01-05T00")
        self.assertEqual(str(times[-1]), "2026-11-23T00")
        self.assertTrue(np.all((times - times[0]).astype(int) % 168 == 0))
        for cut in (CUTOFF.replace(hour=0, minute=59), CUTOFF.replace(tzinfo=None)):
            with self.assertRaises(ValueError):
                wn3.dates(cut)

    def test_validate_exact_axes(self):
        times = wn3.dates(CUTOFF)
        group = fixture(times)
        runs, stats = wn3.validate(group, times)
        np.testing.assert_array_equal(runs, np.arange(12))
        self.assertEqual(stats, (0, 5))
        for key in ("lead_time", "init_time", "x", "y"):
            bad = fixture(times)
            bad[key].data[0] += 1
            with self.assertRaises(ValueError):
                wn3.validate(bad, times)
        group[wn3.FIELD].attrs["units"] = "m"
        with self.assertRaises(ValueError):
            wn3.validate(group, times)

    def test_hour_ending_at_lead_24(self):
        rate = np.zeros((1, 6, 24, 2, 2))
        rate[0, 5, 23] = [[0.001, 0], [np.nan, 0.002]]
        y, x = np.array([0, 1, 0]), np.array([0, 0, 1])
        mm = wn3.amounts(rate, 0, 5, y, x)
        np.testing.assert_allclose(mm, [3.6, np.nan, 0])
        self.assertEqual(mm.dtype, np.float32)
        for bad in (-.001, np.inf):
            rate[0, 5, 23, 0, 0] = bad
            with self.assertRaises(ValueError):
                wn3.amounts(rate, 0, 5, y, x)

    def test_read_size_before_downloading(self):
        store = SimpleNamespace(getsize=AsyncMock(return_value=24_000_000))
        size = asyncio.run(wn3.map_bytes(store, [16], (0, 5)))
        self.assertEqual(size, 48_000_000)
        store.getsize.assert_awaited_with("precipitation_surface/c/16/5/23/0/0")
        store.getsize.return_value = wn3.MAX_MAP_BYTES
        with self.assertRaises(ValueError):
            asyncio.run(wn3.map_bytes(store, [16], (0, 5)))

    def test_station_order_longitude_and_statistics(self):
        sites = np.array(["A002", "A001"]), np.array([-16.64, -15.79]), np.array([-49.22, -47.93])
        y, x = wn3.grid(*sites[1:])
        np.testing.assert_array_equal(y, [734, 742])
        np.testing.assert_array_equal(x, [3108, 3121])
        data = np.array([[[1., 2.], [4., 9.]]], dtype=np.float32)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"result.npz"
            wn3.save(path, sites, wn3.dates(CUTOFF)[:1], data, "test")
            with np.load(path, allow_pickle=False) as z:
                np.testing.assert_array_equal(z["station"], sites[0])
                np.testing.assert_allclose(z["grid_lon"], [-49.2, -47.9])
                np.testing.assert_allclose(z["grid_lat"], [-16.6, -15.8])
                self.assertEqual(z["rain_mm"].shape, (1, 2, 1))
                self.assertEqual(z["init_time"].dtype, np.dtype("datetime64[h]"))
                np.testing.assert_array_equal(z["lead_hour"], [24])
                np.testing.assert_array_equal(z["p90_mm"][:, :, 0], [[4, 9]])
                np.testing.assert_array_equal(z["rain_mm"][:, :, 0], [[1, 2]])
                self.assertEqual(z["snapshot_id"].item(), "test")
