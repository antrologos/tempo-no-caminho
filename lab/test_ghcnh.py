"""Validação offline de disponibilidade, geografia e janela temporal GHCNh."""
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.error import HTTPError

from . import ghcnh as g
from . import sources as s
from .collect import read

NOW = datetime(2026, 12, 19, 4, 31, tzinfo=s.UTC)
END = NOW.replace(minute=0)
START = END - timedelta(hours=719)
PA, GO, MT = "BRM00081682", "BRM00086734", "BRM00086705"
HEADER = ("STATION|DATE|LATITUDE|LONGITUDE|ELEVATION|precipitation|precipitation_Measurement_Code|"
          "precipitation_Quality_Code|precipitation_Report_Type|precipitation_Source_Code|"
          "precipitation_Source_Station_ID|precipitation_6_hour\n")
LOCATIONS = {PA: "-1.3|-47.95|66.5", GO: "-16.65|-49.2167|771.5", MT: "-15.6167|-56.1|152.8"}


def row(station, time, value="0.0", m="", qc=""):
    return (f"{station}|{time:%Y-%m-%dT%H:%M:%S}|{LOCATIONS[station]}|{value}|{m}|{qc}|"
            f"FM94_1|412|WMO-{station[-5:]}|12.0\n")


def fake(url):
    station = url.split("_")[-2]
    data = (HEADER + row(station, START, "0.2") + row(station, END)
            + row(station, END - timedelta(hours=1), "")).encode()
    return data, s.digest(data), NOW


class TestGhcnh(TestCase):
    def test_exact_window_flags_trace_and_units(self):
        rows = [row(PA, START, "4.8"), row(PA, START - timedelta(hours=1), "8.8"),
                row(PA, END + timedelta(hours=1)), row(PA, END - timedelta(minutes=30)), row(PA, END)]
        for i, args in enumerate([("",), ("0", "T"), ("2", "X"), ("1", "", "B"), ("nan",),
                                  ("bad",), ("-999",)], 1):
            rows.append(row(PA, END - timedelta(hours=i), *args))
        stats = Counter()
        point = next(p for p in s.points() if p["point_id"] == "N2C")
        result = list(g.parse((HEADER + "".join(rows)).encode(), point, PA, START, NOW, stats=stats))
        self.assertEqual(g._window(NOW), (START, END))
        self.assertEqual([r["values"]["precipitation_mm"] for r in result], [4.8, 0.0])
        self.assertEqual(result[0]["interval_start"], s.iso(END - timedelta(days=30)))
        self.assertEqual(stats, {"reported_hours": 9, "positive": 1, "explicit_zero": 1,
                                 "off_hour_rows": 1, "missing_precipitation": 1, "trace": 1,
                                 "measurement_flag": 1, "quality_flag": 1, "invalid_value": 3})

    def test_status_and_geography_isolated_for_past_and_new_data(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            info = g.capture(root, fake, lambda: NOW)
            self.assertEqual(info["quality"], {"ok": 2, "suspect": 4})
            report = g.diagnose(root)
            pa = report["stations"][PA]
            self.assertEqual(report["expected_hours"], 720)
            self.assertEqual(pa["eligible_hours"], 2)
            self.assertEqual(pa["hours_without_report"], 717)
            self.assertEqual(pa["raw_counts"]["missing_precipitation"], 1)
            self.assertEqual(report["stations"][GO]["eligible_hours"], 0)
            self.assertEqual(report["stations"][MT]["eligible_hours"], 0)
            self.assertGreater(report["stations"][MT]["oscar_2026_12_19"]["distance_km"], 11)
            records = list(read(next(root.rglob("ghcnh-*.jsonl.gz"))))
            self.assertEqual({r["quality_reason"] for r in records if r["quality"] == "suspect"},
                             {"oscar_status_conflict", "oscar_distance"})
            # Lote anterior sem diagnóstico bruto, com qualidade marcada como válida.
            old = Path(directory) / "old"
            legacy = [{**r, "quality": "ok"} for r in records]
            g.save(old / "2026/12/19/ghcnh-00.json", "ghcnh", legacy, [], [], NOW)
            previous = g.diagnose(old)["stations"]
            self.assertIsNone(previous[PA]["raw_counts"])
            self.assertIsNone(previous[MT]["hours_without_report"])
            self.assertEqual(previous[GO]["eligible_hours"] + previous[MT]["eligible_hours"], 0)

    def test_request_failure_does_not_become_an_observed_gap(self):
        def partial(url):
            if GO in url:
                raise HTTPError(url, 503, "temporary", {}, None)
            return fake(url)

        with TemporaryDirectory() as directory:
            root = Path(directory)
            g.capture(root, partial, lambda: NOW)
            report = g.diagnose(root)
            self.assertEqual(report["errors"][0]["station_id"], GO)
            self.assertIsNone(report["stations"][GO]["hours_without_report"])
            self.assertEqual(report["stations"][PA]["eligible_hours"], 2)

    def test_corrupt_file_fails_closed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            g.capture(root, fake, lambda: NOW)
            path = next(root.rglob("ghcnh-*.json"))
            info = json.loads(path.read_bytes())
            info["requests"][0]["availability"]["positive"] += 1
            path.write_text(json.dumps(info))
            with self.assertRaises(ValueError):
                g.diagnose(root)
