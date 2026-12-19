"""Sem acesso ao GCS. Testes do formato Zarr usam só dados gerados em memória."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from .__main__ import main
from .adapter import FIELDS, GROUP, HOUR, check_request, cycle, frequency, mm, open_group, read_points

INIT = cycle("2025-01-01T00:00Z")
LATER = INIT + 48*HOUR
SITE = {"point_id": "SE1A", "latitude": -23.627, "longitude": -46.655}
CELLS = [(SITE, 1), (SITE, 2)]


class Constraints(unittest.TestCase):
    def test_no_implicit_billing(self):
        with patch("lab.direct.__main__.open_group") as op, contextlib.redirect_stdout(io.StringIO()):
            main(["--init", "2025-01-01T00:00Z", "--cell", "SE1A:1"])
            op.assert_not_called()
        with self.assertRaises(ValueError):
            open_group(project="example", spatial=True)

    def test_valid_not_init(self):
        check_request(INIT, CELLS, INIT + 3*HOUR)
        with self.assertRaises(ValueError):
            check_request(INIT, CELLS, INIT + 3*HOUR - timedelta(seconds=1))
        with self.assertRaises(ValueError):
            check_request(INIT, CELLS*13, LATER)
        with self.assertRaises(ValueError):
            check_request(INIT + 3*HOUR, CELLS, LATER)
        with self.assertRaises(ValueError):
            check_request(cycle("2026-01-01T01:00Z"), [(SITE, 49)], cycle("2026-02-01T00:00Z"))
        with self.assertRaises(ValueError):
            cycle("2025-01-01T00:00")

    def test_units_and_members(self):
        self.assertEqual(mm([.002, -1, float('nan')], "m"), [2, None, None])
        self.assertEqual(mm([2], "mm"), [2])
        with self.assertRaises(ValueError):
            mm([.01], "mm/h")
        seq = [[1, 0, None] + [0]*61, [0, 1, 2] + [0]*61]
        r = frequency(seq)
        self.assertEqual((r["wet_count"], r["member_count"]), (2,63))
        self.assertEqual(r["quality"], "partial")
        self.assertIsNone(frequency([[None]*64])["fraction_of_complete"])
        with self.assertRaises(ValueError):
            frequency([[1]*63])


@unittest.skipUnless(all(importlib.util.find_spec(p) for p in ("xarray", "zarr")), "Dependências opcionais de lab/direct")
class Synthetic(unittest.TestCase):
    def dataset(self, spatial=False):
        import numpy as np
        import xarray as xr
        coords = {"init_time": [np.datetime64("2025-01-01T00:00:00")], "sample": np.arange(63,-1,-1)}
        if spatial:
            coords.update(lead_time=np.array([6],dtype="timedelta64[h]"),
                          lead_subtime=np.arange(-5,1,dtype="timedelta64[h]"),
                          lat_0p1=[-23.7,-23.6], lon_0p1=[313.3,313.4])
        else:
            coords.update(lead_time=np.array([1,2],dtype="timedelta64[h]"),
                          lat=[-23.7,-23.6], lon=[313.3,313.4])
        arr = np.zeros(tuple(map(len,coords.values())), dtype=float)
        series = arr.reshape(64,-1,2,2)
        series[0,0,1,0], series[1,1,1,0], series[2,1,1,0] = .001, .002, np.nan
        ds = xr.Dataset({FIELDS[0]:(tuple(coords),arr,{"units":"m"})},coords=coords)
        ds["is_processed"] = ("init_time",[True])
        ds["max_lead_hours"] = ("init_time",np.array([360],dtype="timedelta64[h]"))
        return ds

    def test_spatial_offsets(self):
        rows = read_points(self.dataset(True), INIT, CELLS, FIELDS[0], LATER, spatial=True)
        self.assertEqual(rows[1]["values"]["members_mm"][:3],[0,2,None])
        self.assertEqual(rows[1]["valid_at"],"2025-01-01T02:00:00Z")

    def test_zarr_v3(self):
        with tempfile.TemporaryDirectory() as directory:
            self.dataset().to_zarr(directory, group=GROUP, mode="w", zarr_format=3, consolidated=True)
            with open_group(local=Path(directory)) as ds:
                rows = read_points(ds, INIT, CELLS, FIELDS[0], LATER)
            with patch("lab.direct.__main__.atomic") as write, contextlib.redirect_stdout(io.StringIO()):
                main(["--init", "2025-01-01T00:00Z", "--cell", "SE1A:1", "--cell", "SE1A:2", "--local", directory])
                package = json.loads(write.call_args.args[1])
                self.assertFalse(package["eligible_for_prospective"])
                self.assertEqual(package["any_point"]["member_count"], 63)
                self.assertEqual(package["any_point"]["wet_count"], 2)
                self.assertEqual(package["origin"], "local-unverified")
        self.assertEqual(rows[0]["values"]["members_mm"][:2],[1,0])
        self.assertEqual(rows[0]["values"]["member_ids"][0],63)
        self.assertAlmostEqual(rows[0]["grid_lon"],-46.7)
        self.assertEqual(rows[1]["values"]["member_count"],63)
        self.assertIsNone(rows[1]["available_at"])

    def test_readiness(self):
        ds = self.dataset()
        ds["is_processed"] = ("init_time",[False])
        with self.assertRaises(ValueError):
            read_points(ds, INIT, CELLS, FIELDS[0], LATER)
        ds["is_processed"] = ("init_time",[True])
        ds["max_lead_hours"] = ("init_time",[HOUR])
        with self.assertRaises(ValueError):
            read_points(ds, INIT, CELLS, FIELDS[0], LATER)
