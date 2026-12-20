"""Testes locais do arquivo estatístico anual, sem tráfego de rede."""
import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from . import wn_annual as annual


def layout():
    meta = {
        "init_time": {"shape": [1464], "attributes": {"units": "hours since 2024-01-01 00:00:00"}},
        "lead_time": {"shape": [360], "attributes": {"units": "hours"}},
        "lat_0p1": {"shape": [1801]},
        "lon_0p1": {"shape": [3600]},
    }
    for stat in ("mean", "p90"):
        meta["total_precipitation_1hr_" + stat] = {
            "shape": [1464, 360, 1801, 3600], "data_type": "float32",
            "dimension_names": ["init_time", "lead_time", "lat_0p1", "lon_0p1"],
            "chunk_grid": {"configuration": {"chunk_shape": [1, 1, 1801, 3600]}},
            "codecs": [{"name": "bytes", "configuration": {"endian": "little"}}, {"name": "zstd"}],
            "attributes": {"units": "m", "grid_degrees": .1, "step_type": "accumulated"},
        }
    return meta


class AnnualTests(TestCase):
    def test_calendar_balances_dates_and_leads(self):
        schedule = list(annual.calendar())
        self.assertEqual(len(schedule), 105)
        self.assertEqual([str(t)[:10] for t, _ in schedule[:3]],
                         ["2024-01-01", "2024-04-01", "2024-07-01"])
        for i, (t, h) in enumerate(sorted(schedule)):
            self.assertEqual(t, np.datetime64("2024-01-01T00") + np.timedelta64(168*i, "h"))
            self.assertEqual(h, (12, 18, 30, 39, 48, 57, 69, 78)[i % 8])

    def test_index_leap_year_and_hour_ending(self):
        url = annual.key(np.datetime64("2024-12-30T00"), 48, "p90")
        self.assertTrue(url.endswith("2024/6hr_inits.zarr/total_precipitation_1hr_p90/c/1456/47/0/0"))
        url = annual.key(np.datetime64("2025-01-06T00"), 57, "mean")
        self.assertTrue(url.endswith("2025/6hr_inits.zarr/total_precipitation_1hr_mean/c/20/56/0/0"))
        for t in ("2026-01-05T00", "2024-01-01T02"):
            with self.assertRaises(ValueError):
                annual.key(np.datetime64(t), 12, "mean")

    def test_axes_and_units(self):
        annual.validate(layout(), 2024)
        bad = layout()
        bad["total_precipitation_1hr_mean"]["attributes"]["units"] = "mm"
        with self.assertRaises(ValueError):
            annual.validate(bad, 2024)
        with self.assertRaises(ValueError):
            annual.validate(layout(), 2025)

    def test_range_etag_and_persistent_limit(self):
        head, body = BytesIO(), BytesIO(b"a"*56)
        head.headers = {"Content-Length": "100", "ETag": '"fixed"'}
        body.status = 206
        body.headers = {"Content-Length": "56", "Content-Range": "bytes 0-55/100"}
        with TemporaryDirectory() as tmp, patch.object(annual, "urlopen", side_effect=[head, body]) as get:
            ledger = Path(tmp)/"bytes"
            self.assertEqual(annual.fetch(annual.BASE, ledger, Lock()), b"a"*56)
            self.assertEqual(get.call_args.args[0].headers["Range"], "bytes=0-55")
            self.assertEqual(get.call_args.args[0].headers["If-match"], '"fixed"')
            self.assertEqual(int(ledger.read_text()), 56)
            extra = BytesIO()
            extra.headers = head.headers
            get.side_effect = [extra]
            with patch.object(annual, "LIMIT", 111), self.assertRaises(ValueError):
                annual.fetch(annual.BASE, ledger, Lock())
            self.assertEqual(get.call_count, 3)

    def test_incomplete_range_is_counted_and_rejected(self):
        head, body = BytesIO(), BytesIO(b"a"*30)
        head.headers = {"Content-Length": "100", "ETag": '"fixed"'}
        body.status = 206
        body.headers = {"Content-Length": "56", "Content-Range": "bytes 0-55/100"}
        with TemporaryDirectory() as tmp, patch.object(annual, "urlopen", side_effect=[head, body]):
            ledger = Path(tmp)/"bytes"
            with self.assertRaises(OSError):
                annual.fetch(annual.BASE, ledger, Lock())
            self.assertEqual(int(ledger.read_text()), 56)

    def test_offline_keeps_complete_pairs_and_station_order(self):
        with TemporaryDirectory() as tmp, patch.object(annual, "urlopen", side_effect=AssertionError):
            base = Path(tmp)
            csv, output = base/"stations.csv", base/"annual.npz"
            csv.write_text("station,lat,lon\nS3,-10,-50\nS1,0,-60\n")
            sites = annual.wn3.stations(csv)
            idx = np.stack(annual.wn3.grid(*sites[1:])).astype("<i4")
            folder = base / annual.ARCHIVE / hashlib.sha256(idx.tobytes()).hexdigest()
            folder.mkdir(parents=True)
            for k, vals in [("2024-01-01-12-mean", [1, 2]), ("2024-01-01-12-p90", [6, 7]),
                            ("2024-04-01-57-mean", [3, 4])]:
                np.save(folder/(k+".npy"), np.array(vals, dtype=np.float32))
            annual.collect(csv, base, output, offline=True)
            with np.load(output, allow_pickle=False) as result:
                self.assertEqual(result["snapshot_id"].item(), annual.ARCHIVE)
                self.assertEqual(result["duration_h"].item(), 1)
                np.testing.assert_array_equal(result["station"], ["S3", "S1"])
                np.testing.assert_array_equal(result["rain_mm"], [[1, 2]])
                np.testing.assert_array_equal(result["p90_mm"], [[6, 7]])
                np.testing.assert_array_equal(result["lead_hour"], [12])
