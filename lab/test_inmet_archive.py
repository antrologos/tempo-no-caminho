"""Amostras sintéticas, sem baixar ou incluir séries particulares no projeto."""
from datetime import datetime
import io
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from . import collect, inmet, inmet_archive as archive, sources as s

NOW = datetime(2026, 1, 2, tzinfo=s.UTC)
SAMPLE = """REGIÃO:;N
UF:;AM
ESTAÇÃO:;Exemplo
CÓDIGO (WMO) :;A101
LATITUDE (graus):;-3,039
LONGITUDE:;-60,05
ALTITUDE (m):;76
DATA (YYYY-MM-DD);HORA (UTC);PRECIPITAÇÃO TOTAL, HORÁRIO (mm);VENTO, VELOCIDADE HORÁRIA (m/s);TEMPERATURA DO AR - BULBO SECO, HORARIA (°C);UMIDADE RELATIVA DO AR, HORARIA (%);
2025-01-01;00:00;,2;1,5;15,2;82;
01/01/2025;01:00:00;0;2;14;101;
2025/01/01;0300 UTC;-9999,00;;-9999;;
"""


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "2025.zip"
        self.panel = self.root / "stations.csv"
        self.panel.write_text("point_id,inmet_id,latitude,longitude,altitude_m,wmo_id\nIN00001,A101,-3.039,-60.05,76,00001\n")

    def pack(self, *extra):
        with ZipFile(self.src, "w", compression=ZIP_DEFLATED) as z:
            z.writestr("2025/estacao.CSV", SAMPLE.encode("latin1"))
            for name, payload in extra:
                z.writestr(name, payload)

    def test_legacy_utc_and_missing_data(self):
        for encoding in ("latin1", "utf-8-sig"):
            rows = list(inmet.parse(SAMPLE.encode(encoding), s.points(), NOW))
            self.assertEqual(rows[0]["interval_start"], "2024-12-31T23:00:00Z")
            self.assertEqual(rows[0]["values"], {"precipitation_mm": .2, "wind_speed_kmh": 5.4,
                                                  "temperature_c": 15.2, "relative_humidity_pct": 82})
            self.assertEqual(rows[1]["quality"], "partial")
            self.assertEqual(rows[1]["values"]["precipitation_mm"], 0)
            self.assertEqual(rows[2]["quality"], "missing")

    def test_fail_closed(self):
        for old, new in (("A101", "../A101"), ("-3,039", "-3,09"), (";76", ";176,1"),
                         (";76", ";"), ("-60,05", "NULL"), ("HORA (UTC)", "HORA LOCAL"),
                         ("HORÁRIO (mm)", "DIÁRIO (mm)"), ("0300 UTC", "0310 UTC"),
                         ("0300 UTC", "0100 UTC"), ("0300 UTC", "2400 UTC"),
                         ("2025/01/01", "2027/01/01")):
            with self.subTest(new=new), self.assertRaises(ValueError):
                list(inmet.parse(SAMPLE.replace(old, new).encode(), s.points(), NOW))
        self.assertEqual(len(list(inmet.parse(SAMPLE.replace(";76", ";176").encode(), s.points(), NOW))), 3)

    def test_ingest_custom_panel_and_repeat(self):
        self.pack(("2025/outro.csv", SAMPLE.replace("A101", "A882")), ("nota.txt", "xyz"))
        for _ in range(2):
            result, catalog = archive.ingest(self.src, self.root, panel=self.panel, year=2025)
            self.assertEqual(result, json.loads(catalog.read_bytes()))
            self.assertEqual((result["records"], result["matched"]), (3, 1))
        record = result["stations"]["A101"]
        self.assertEqual(record["rain_hours"], 2)
        self.assertEqual(record["rain_coverage"], .5)
        self.assertEqual(record["gaps"], 1)
        self.assertEqual(record["last_rain_utc"], "2025-01-01T01:00:00Z")
        self.assertIn("unmatched", result["stations"]["A882"])
        manifests = list(self.root.glob("*/*/*/*-*.json"))
        self.assertEqual(len(manifests), 1)
        self.assertEqual(collect.verify(manifests[0])["panel_sha256"], s.digest(self.panel.read_bytes()))
        row = next(collect.read(manifests[0].with_suffix(".jsonl.gz")))
        self.assertEqual((row["point_id"], row["station_id"]), ("IN00001", "A101"))

    def test_local_csv_catalog_and_year(self):
        src = self.root / "station.CSV"
        src.write_text(SAMPLE)
        result, _ = archive.ingest(src, self.root, catalog_only=True)
        self.assertEqual((result["year"], result["records"], result["matched"]), (2025, 0, 1))
        self.assertFalse(list(self.root.rglob("*.jsonl.gz")))
        with self.assertRaises(ValueError):
            archive.ingest(src, self.root, year=2024)
        with self.assertRaises(ValueError):
            archive.ingest(src, s.POINTS.parent)

    def test_unsafe_zip_or_duplicate_station(self):
        link = ZipInfo("link.csv")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for name, data in (("../escape.csv", "x"), ("C:/x.csv", "x"), ("/x", "x"),
                           ("2025/ESTACAO.csv", "x"), (link, "../foo"),
                           ("a.csv", "x" * 200000), ("other.csv", SAMPLE)):
            self.pack((name, data))
            with self.subTest(name=name), self.assertRaises(ValueError):
                archive.ingest(self.src, self.root)
            self.assertFalse((self.root / "private").exists())

    def test_errors_are_visible(self):
        self.pack(("invalid.csv", "sem dados"))
        result, _ = archive.ingest(self.src, self.root)
        self.assertEqual(result["errors"][0]["entry"], 2)
        self.assertEqual(result["records"], 3)

    def test_download_source_and_fallback(self):
        self.pack()
        response = io.BytesIO(self.src.read_bytes())
        response.status = 200
        response.geturl = lambda: archive.BASE + "2025.zip"
        error = HTTPError(archive.BASE, 404, "missing", {}, None)
        with patch.object(s, "now", return_value=NOW), patch.object(archive, "urlopen", side_effect=[error, error, response]):
            year, url = archive.download(self.root / "download.zip")
        self.assertEqual(year, 2025)
        self.assertEqual(url, archive.BASE + "2025.zip")
        with patch.object(archive, "urlopen", side_effect=HTTPError(archive.BASE, 403, "denied", {}, None)) as req:
            with self.assertRaises(HTTPError):
                archive.download(self.root / "download.zip", 2025)
            self.assertEqual(req.call_count, 1)
