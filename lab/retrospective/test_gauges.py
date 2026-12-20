"""Testes com CSVs sintéticos no formato anual do INMET, sem acesso à rede."""
from collections import Counter
from contextlib import redirect_stdout
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

from . import gauges as g


HEADER = """REGIAO:;NE
UF:;PI
ESTACAO:;Exemplo do Piauí
CODIGO (WMO):;A361
LATITUDE:;-5,349
LONGITUDE:;-41,512
ALTITUDE:;NULL
DATA DE FUNDACAO:;01/01/00
Data;Hora UTC;PRECIPITAÇÃO TOTAL, HORÁRIO (mm);PRESSAO;
"""
NAME = "INMET_NE_PI_A361_EXEMPLO.CSV"


class GaugeTests(unittest.TestCase):
    def test_header_region_code_and_units(self):
        for encoding in ("latin1", "utf-8-sig"):
            meta = g.location(HEADER.encode(encoding), "2025/" + NAME)
            self.assertEqual(meta["name"], "Exemplo do Piauí")
            self.assertEqual(meta["lat"], -5.349)
            self.assertIsNone(meta["altitude_m"])
        for old, bad in (("NE", "CO"), ("PI", "XX"), ("A361", "A362"), ("-5,349", "NaN"),
                         ("UTC", "local"), ("HORÁRIO", "DIÁRIO"), ("(mm)", "(cm)")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                g.location(HEADER.replace(old, bad).encode(), NAME)

    def test_station_continuity(self):
        site = g.location(HEADER.encode(), NAME)
        self.assertTrue(g.same_site(site, dict(site, lat=-5.35)))
        self.assertFalse(g.same_site(site, dict(site, lat=-5.37)))
        self.assertFalse(g.same_site(site, dict(site, uf="BA")))
        self.assertFalse(g.same_site(dict(site, altitude_m=250), dict(site, altitude_m=40)))

    def test_hour_ending_and_invalid_readings(self):
        index = g.hours(2024)
        rows = [f"2024/02/29;{i:02d}00 UTC;{value};".encode()
                for i, value in enumerate(["0", ",2", "", "-9999", "-1", "301", "Inf",
                                           "NaN", "x", "1", "15,6"])]
        rows.extend([b"2024/02/29;0900 UTC;0;", b"2024/02/29;0900 UTC;3;",
                     b"2024/02/30;0300 UTC;1;", b"2024/01/01;2400 UTC;2;",
                     b"2025/01/01;0300 UTC;1;", b"2024/01/01;0030 UTC;1;"])
        values, counts = g.parse_rain(rows, index)
        self.assertEqual(counts["duplicate_rows"], 2)
        self.assertEqual(counts["invalid_timestamp"], 4)
        self.assertEqual(counts["missing"], 2)
        self.assertEqual(counts["invalid_mm"], 5)
        np.testing.assert_allclose(values[np.isfinite(values)], [0, .2, 15.6])
        self.assertTrue(np.isnan(values[59 * 24 + 9]))
        self.assertEqual(values[59 * 24], 0)
        self.assertNotIn(b"2026/12/01;0000 UTC;", g.hours(2026))

    def test_suspected_sensor_preserves_partial_series(self):
        values = np.zeros(2981 + 5035, dtype=np.float32)
        values[2981:] = np.nan
        counts = Counter()
        g.screen(values, counts)
        self.assertEqual(counts["all_zero"], 2981)
        self.assertTrue(np.isnan(values).all())
        values[:3000] = 0
        values[15:39] = 3
        values[40:63] = .2
        g.screen(values, counts)
        self.assertEqual(counts["flat_positive"], 24)
        self.assertEqual(counts["valid"], 3000 - 24)
        self.assertEqual(counts["wet"], 23)
        self.assertTrue(np.isnan(values[15:39]).all())

    def test_three_years_and_moved_gauge(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            paths = {year: root / f"{year}.zip" for year in g.YEARS}
            for year, path in paths.items():
                header = HEADER.replace("-5,349", "-7,000") if year == 2025 else HEADER
                with ZipFile(path, "w") as z:
                    rows = f"{year}/01/01;0000 UTC;2;\n"
                    if year == 2026:
                        rows += "2026/11/30;2300 UTC;,8;\n2026/12/01;0000 UTC;6;\n"
                    z.writestr(NAME, (header + rows).encode("latin1"))
            g.prepare(paths, root)
            with (root / "stations.csv").open(encoding="utf8") as f:
                self.assertEqual(next(csv.DictReader(f))["station"], "A361")
            with np.load(root / "gauges.npz", allow_pickle=False) as file:
                self.assertEqual(file["station"].tolist(), ["A361"])
                self.assertEqual(file["end"].dtype, np.int64)
                self.assertTrue(np.all(np.diff(file["end"]) == 3600))
                self.assertEqual(file["end"][0], g.START.timestamp())
                self.assertEqual(file["end"][-1], g.STOP.timestamp() - 3600)
                values = file["mm"]
                self.assertEqual(values.shape, (1, 25560))
                self.assertEqual(values.dtype, np.float32)
                self.assertEqual(values[0, 0], 2)
                self.assertTrue(np.isnan(values[0, 8784]))
                self.assertAlmostEqual(values[0, -1], .8)
                self.assertEqual(np.isfinite(values).sum(), 3)
            audit = json.loads((root / "gauges.json").read_text())
            self.assertEqual(audit["2025"]["totals"]["different_site"], 1)
            self.assertEqual(audit["2026"]["totals"]["invalid_timestamp"], 1)
            with ZipFile(paths[2026], "a") as z:
                z.writestr("sub/" + NAME, (HEADER + rows).encode())
            with self.assertRaisesRegex(ValueError, "repetida"):
                g.prepare(paths, root)

    def test_consecutive_cli_archives_extend_hours_only(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            paths = {year: root / f"{year}.zip" for year in g.AVAILABLE_YEARS}
            for year, path in paths.items():
                row = f"{year}/01/01;0000 UTC;{year - 2020};\n"
                with ZipFile(path, "w") as z:
                    header = HEADER.replace("-5,349", "-7,000") if year == 2022 else HEADER
                    z.writestr(NAME, (header + row).encode("latin1"))
                    # A001 só aparece antes de 2024. A última série de B002 é a de 2024.
                    for code, last in (("A001", 2023), ("B002", 2024)):
                        if year <= last:
                            z.writestr(NAME.replace("A361", code), HEADER.replace("A361", code) + row)
            for start in (2024, 2023, 2022, 2021):
                out = root / f"from-{start}"
                args = ["gauges", "--out", str(out), *(str(paths[y]) for y in range(start, 2027))]
                with patch("sys.argv", args), redirect_stdout(io.StringIO()):
                    g.main()
                listing = (out / "stations.csv").read_bytes()
                audit = json.loads((out / "gauges.json").read_text())
                with np.load(out / "gauges.npz", allow_pickle=False) as data:
                    self.assertEqual(data["station"].tolist(), ["A361", "B002"])
                    if start == 2024:
                        baseline, ids = data["mm"], listing
                    self.assertEqual(listing, ids)
                    np.testing.assert_array_equal(data["mm"][:, -25560:], baseline)
                    self.assertEqual(data["mm"].shape, (2, 25560 + 8760 * (2024 - start)))
                    self.assertEqual(data["end"][0], g.START.replace(year=start).timestamp())
                    for year in range(start, 2024):
                        offset = 8760 * (year - start)
                        self.assertEqual(audit[str(year)]["excluded_stations"], ["A001"])
                        self.assertEqual(data["mm"][1, offset], year - 2020)
                        if year == 2022:
                            self.assertTrue(np.isnan(data["mm"][0, offset]))
                            self.assertEqual(audit["2022"]["totals"]["different_site"], 1)
                        else:
                            self.assertEqual(data["mm"][0, offset], year - 2020)

    def test_reject_gap_invalid_start_or_incomplete_panel(self):
        with TemporaryDirectory() as directory:
            for years in ((2022, 2024, 2025, 2026), (2025, 2026), range(2020, 2027)):
                with self.subTest(years=years), self.assertRaisesRegex(ValueError, "consecutivos"):
                    g.prepare(dict.fromkeys(years), directory)


if __name__ == "__main__":
    unittest.main()
