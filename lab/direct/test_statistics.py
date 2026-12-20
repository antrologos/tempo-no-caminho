"""Verificação offline com uma grade sintética e armazenamento local."""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import statistics as stats
from .adapter import HOUR, cycle

INIT = cycle("2026-10-01T00:00Z")
ARGS = ["--init", "2026-10-01T00:00Z", "--point", "IN81609", "--lead", "24", "--hours", "2"]
SITE = {"point_id": "IN81609", "latitude": 3.81361, "longitude": -51.8625}


class Offline(unittest.TestCase):
    def setUp(self):
        clock = patch.object(stats.s, "now", return_value=INIT + 26 * HOUR)
        self.addCleanup(clock.stop)
        clock.start()

    def failure(self, args):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
            stats.main(args)
        self.assertEqual(error.exception.code, 2)
        return stderr.getvalue()

    def test_default_and_rejections_never_connect(self):
        with patch.object(stats, "store") as storage, patch.object(stats, "atomic") as write:
            with contextlib.redirect_stdout(io.StringIO()):
                stats.main(ARGS)
            for args in (["--check", "--extract"], ["--check", "--point", "IN81609"],
                         ["--requester-pays", "xyz"], ["--extract"], ARGS + ["--extr"],
                         ARGS + ["--extract", "--point", "x"], ARGS + ["--extract", "--hours", "0"],
                         ARGS + ["--extract", "--hours", "25"], ARGS + ["--extract", "--lead", "0"],
                         ARGS + ["--extract", "--hours", "3"], ARGS + ["--extract", "--init", "2026-10-01"]):
                self.failure(args)
            storage.assert_not_called()
            write.assert_not_called()

    def test_check_does_not_echo_credentials(self):
        import types
        from unittest.mock import Mock

        for exc in (PermissionError("exemplo-privado"), RuntimeError("exemplo-privado")):
            head = Mock(side_effect=exc)
            with patch.dict("sys.modules", {"obstore": types.SimpleNamespace(head=head)}), \
                    patch.object(stats, "store", return_value="simulado"), patch.object(stats, "atomic") as write:
                message = self.failure(["--check"])
                head.assert_called_once_with("simulado", "res_0p1/zarr.json")
                write.assert_not_called()
                self.assertNotIn("exemplo-privado", message)
                if isinstance(exc, PermissionError):
                    self.assertIn("403", message)


@unittest.skipUnless(all(importlib.util.find_spec(p) for p in ("xarray", "zarr", "obstore")),
                     "Dependências opcionais de lab/direct")
class Synthetic(unittest.TestCase):
    def dataset(self):
        import numpy as np
        import xarray as xr
        coords = {"init_time": [np.datetime64("2026-10-01T00:00:00")],
                  "lead_time": np.array([23, 24, 25], dtype="timedelta64[h]"),
                  "lat": [3.7, 3.8], "lon": [308.1, 308.2]}
        ds = xr.Dataset(coords=coords)
        for name, amount in zip(stats.FIELDS, (3, 0, 1, 2, 3, 9)):
            values = np.full((1, 3, 2, 2), np.nan)
            values[0, 1, 1, 0] = amount / 1000
            ds[name] = (tuple(coords), values, {"units": "m"})
        ds[stats.FIELD + "_mean"].values[0, 2, 1, 0] = .002
        ds["is_processed"] = ("init_time", [True])
        ds["max_lead_hours"] = ("init_time", np.array([360], dtype="timedelta64[h]"))
        return ds

    def test_only_statistics_no_billing_header(self):
        with patch.dict(os.environ, {"APPDATA": "/ficticio"}, clear=True), \
                patch.object(Path, "home", return_value=Path("/ficticio")), \
                patch.object(Path, "is_file", return_value=True), patch("obstore.store.GCSStore") as factory:
            stats.store()
            config = factory.call_args.kwargs
            self.assertEqual(config["bucket"], "weathernext_3_0_0_statistics")
            self.assertEqual(config["prefix"], "zarr/predictions.zarr")
            self.assertNotIn("client_options", config)
            os.environ["GOOGLE_BASE_URL"] = "https://invalid.example"
            with self.assertRaises(stats.InvalidRequest):
                stats.store()
            factory.assert_called_once()

    def test_local_roundtrip(self):
        from obstore.store import LocalStore
        with tempfile.TemporaryDirectory() as directory:
            self.dataset().to_zarr(directory, group="res_0p1", mode="w", zarr_format=3, consolidated=True)
            with patch.object(stats, "store", return_value=LocalStore(directory)), \
                    patch.object(stats.s, "now", return_value=INIT + 26 * HOUR), \
                    patch.object(stats, "atomic") as write, contextlib.redirect_stdout(io.StringIO()):
                stats.main(["--check"])
                write.assert_not_called()
                stats.main(ARGS + ["--extract"])
                write.assert_called_once()
            path, payload = write.call_args.args
            self.assertEqual(path, stats.OUTPUT / (stats.s.digest(payload) + ".json"))
            record = json.loads(payload)
            self.assertFalse(record["eligible_for_prospective"])
            first, second = record["rows"]
            self.assertIsNone(first["available_at"])
            self.assertEqual(first["interval_start"], "2026-10-01T23:00:00Z")
            self.assertEqual(first["valid_at"], "2026-10-02T00:00:00Z")
            self.assertAlmostEqual(first["grid_lon"], -51.9)
            self.assertEqual(first["values"], {"precipitation_mm": 3, "p10_mm": 0, "p25_mm": 1,
                                               "p50_mm": 2, "p75_mm": 3, "p90_mm": 9})
            self.assertEqual(second["quality"], "partial")
            self.assertIsNone(second["values"]["p10_mm"])
            self.assertEqual(second["values"]["precipitation_mm"], 2)

    def test_bad_data(self):
        ds = self.dataset()
        def read():
            return stats.read_rows(ds, INIT, SITE, [24, 25])
        ds["is_processed"].values[0] = False
        with self.assertRaises(stats.InvalidRequest):
            read()
        ds["is_processed"].values[0] = True
        ds["max_lead_hours"].values[0] = ds["lead_time"].values[1]
        with self.assertRaises(stats.InvalidRequest):
            read()
        ds = self.dataset()
        ds[stats.FIELD + "_mean"].attrs["units"] = "mm/h"
        with self.assertRaises(stats.InvalidRequest):
            read()
        ds = self.dataset()
        ds[stats.FIELD + "_p10"].values[0, 1, 1, 0] = .010
        with self.assertRaises(stats.InvalidRequest):
            read()
        with self.assertRaises(KeyError):
            stats.read_rows(ds, INIT, {**SITE, "latitude": -9}, [24])
