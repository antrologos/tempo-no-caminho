"""Ensaios locais sem conexão ou credenciais."""
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.error import HTTPError

from . import collect as c
from . import inmet
from . import sources as s

NOW = datetime(2026, 1, 1, 0, 30, tzinfo=s.UTC)


def weather(times):
    p = s.points()[0]
    return {"latitude": p["latitude"], "longitude": p["longitude"], "utc_offset_seconds": 0,
            "hourly": {"time": times}, "hourly_units": {}}


def awc(text="METAR SBEG 010000Z 10003KT 9999 FEW030 27/20 Q1014"):
    return {"icaoId": "SBEG", "lat": -3.039, "lon": -60.05, "elev": 69,
            "metarType": "METAR", "rawOb": text, "obsTime": NOW.timestamp(),
            "temp": 27, "wspd": 3, "qcField": 0}


class TestCollect(TestCase):
    def test_panel(self):
        pts = s.points()
        self.assertEqual(len({p["region"] for p in pts}), 5)
        self.assertEqual(len({p["corridor"] for p in pts}), 10)
        self.assertEqual(len({p["station_id"] for p in pts if p["role"] == "station"}), 10)
        self.assertNotIn("aqui", s.url_for("awc", pts, 8))

    def test_no_future_or_incomplete_historical_wn3(self):
        doc = weather(["2025-12-31T23:00", "2026-01-01T00:00", "2026-01-01T01:00"])
        doc["hourly"]["precipitation_p90"] = [3, 2, 1]
        doc["hourly_units"]["precipitation_p90"] = "mm"
        rows = list(s.om_records("history", s.points()[:1], doc, NOW))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["kind"], "hindcast")
        self.assertEqual(rows[0]["values"]["p90_mm"], 3)
        self.assertNotIn("precipitation_probability", rows[0]["values"])
        self.assertIn("forecast_hours=0", s.url_for("history", s.points()[:1], 6))

    def test_ensemble_threshold_and_gap(self):
        doc = weather(["2026-01-01T01:00", "2026-01-01T02:00"])
        for alias, members in s.ENSEMBLES.values():
            for i in range(members):
                key = f"precipitation_member{i:02d}_{alias}" if i else f"precipitation_{alias}"
                doc["hourly"][key] = [0.2 if i else 0.1, 0.2 if i else None]
                doc["hourly_units"][key] = "mm"
        rows = list(s.om_records("ensemble", s.points()[:1], doc, NOW))
        self.assertEqual(sum(r["values"]["member_count"] for r in rows[:3]), 122)
        self.assertAlmostEqual(rows[0]["values"]["precipitation_probability"], 50 / 51)
        self.assertIsNone(rows[3]["values"]["precipitation_probability"])

    def test_unexpected_units_rejected(self):
        doc = weather(["2026-01-01T01:00"])
        doc["hourly"]["precipitation_ecmwf_ifs"] = [0]
        doc["hourly_units"]["precipitation_ecmwf_ifs"] = "inch"
        with self.assertRaises(ValueError):
            list(s.om_records("forecast", s.points()[:1], doc, NOW))

    def test_no_probability_with_visibility(self):
        doc = weather(["2026-01-01T01:00"])
        doc["hourly"]["visibility_gfs_seamless"] = [700]
        doc["hourly_units"]["visibility_gfs_seamless"] = "m"
        rows = list(s.om_records("forecast", s.points()[:1], doc, NOW))
        self.assertEqual(rows[0]["quality"], "missing")
        self.assertEqual(rows[1]["quality"], "partial")
        self.assertEqual(rows[1]["values"]["visibility_m"], 700)
        self.assertIsNone(rows[1]["values"]["precipitation_mm"])

    def test_airport_recovery_after_gateway_timeout(self):
        from unittest.mock import patch
        def outage(url):
            raise HTTPError(url, 504, "gateway timeout", {}, None)
        with TemporaryDirectory() as tmp, patch("lab.collect.time.sleep") as pause:
            root = Path(tmp)
            first = c.collect(root,"observations",8,fetch=outage,clock=lambda:NOW)
            self.assertEqual(first["records"],0)
            pause.assert_called_once()
            original = root/"2026/01/01/observations-00.json"
            later = NOW + timedelta(minutes=8)
            good = lambda url: ([awc()], "sha", later)
            result = c.collect(root,"observations",8,fetch=good,clock=lambda:later)
            self.assertEqual(result["records"],1)
            self.assertEqual(result["decision_at"],s.iso(later))
            self.assertEqual(result["requests"][0]["recovered_manifest_sha256"],s.digest(original.read_bytes()))
            self.assertEqual(c.verify(original)["errors"][0]["reason"],"HTTP 504")
            self.assertEqual(c.collect(root,"observations",8,fetch=outage,clock=lambda:later),result)
            pause.assert_called_once()

    def test_metar(self):
        report = awc("SPECI SBEG 010015Z 10003KT 020V120 0600 VCTS FG")
        report.update(wxString="VCTS FG", metarType="SPECI")
        point = next(s.awc_records(s.points(), [report], NOW))
        v = point["values"]
        self.assertEqual(point["distance_km"], 0)
        self.assertEqual(v["visibility_m"], 600)
        self.assertTrue(v["thunder_vicinity"])
        self.assertTrue(v["fog"])
        self.assertFalse(v["thunder"])
        self.assertAlmostEqual(v["wind_speed_kmh"], 5.56)
        self.assertIsNone(v["gust_kmh"])
        self.assertNotIn("precipitation_mm", v)
        self.assertEqual(s.visibility("CAVOK", 6.21), (10000, True))
        self.assertEqual(s.visibility("10003KT 9999", 6.21), (10000, True))
        self.assertEqual(s.visibility("", 1), (1609, False))

    def test_bad_metar_is_not_dry(self):
        report = awc("METAR SBEG 010000Z AUTO 10003KT //// Q1014")
        report.update(qcField=2)
        row = next(s.awc_records(s.points(), [report], NOW))
        self.assertEqual(row["quality"], "suspect")
        self.assertIsNone(row["values"]["rain"])
        self.assertEqual(list(s.awc_records(s.points(), [awc("SBEG NIL")], NOW)), [])

    def test_idempotent_and_corruption_detection(self):
        calls = []
        def stub(url):
            calls.append(url)
            return [awc()], "a" * 64, NOW
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            def run():
                return c.collect(root, "observations", 8, fetch=stub, clock=lambda: NOW, compact=True)
            self.assertEqual(run(), run())
            self.assertEqual(len(calls), 1)
            path = next(root.rglob("*.jsonl.gz"))
            self.assertNotIn("original", next(c.read(path)))
            path.write_bytes(b"damaged")
            with self.assertRaises(ValueError):
                run()

    def test_no_retry_on_quota(self):
        calls = []
        def stub(url):
            calls.append(url)
            raise HTTPError(url, 429, "too many", {}, None)
        with TemporaryDirectory() as tmp:
            summary = c.collect(Path(tmp), "forecasts", 24, fetch=stub, clock=lambda: NOW)
            self.assertEqual(summary["records"], 0)
            self.assertEqual(summary["errors"][0]["reason"], "HTTP 429")
            self.assertEqual(len(calls), 1)

    def test_budget(self):
        with TemporaryDirectory() as tmp:
            c.atomic(Path(tmp) / "quota.json", c.encode([{"cost": c.BUDGET - 1, "time": 0}]))
            with self.assertRaises(RuntimeError):
                c.quota(Path(tmp), 2, NOW)

    def test_inmet_hourly(self):
        sample = """CODIGO (WMO):;A101
LATITUDE:;-3,039
LONGITUDE:;-60,05
ALTITUDE:;69
Data;Hora UTC;PRECIPITAÇÃO TOTAL, HORÁRIO (mm);VENTO, RAJADA MAXIMA (m/s)
2025/12/31;2200 UTC;0,4;10
2025/12/31;2300 UTC;-9999;
""".encode("latin1")
        rows = list(inmet.parse(sample, s.points(), NOW))
        self.assertEqual(rows[0]["duration_minutes"], 60)
        self.assertEqual(rows[0]["values"]["precipitation_mm"], 0.4)
        self.assertEqual(rows[0]["values"]["gust_kmh"], 36)
        self.assertEqual(rows[1]["quality"], "missing")
        self.assertEqual(rows[0]["valid_at"], rows[1]["interval_start"])
        with self.assertRaises(ValueError):
            list(inmet.parse(sample, s.points(), NOW - timedelta(days=7)))

    def test_ghcnh_only_explicit_hourly_measurements(self):
        from .ghcnh import parse

        head = ("STATION|DATE|LATITUDE|LONGITUDE|ELEVATION|precipitation|precipitation_Measurement_Code|"
                "precipitation_Quality_Code|precipitation_Report_Type|precipitation_Source_Code|"
                "precipitation_Source_Station_ID|precipitation_6_hour\n")
        row = "BRM00081682|2025-12-31T23:00:00|-1.3|-47.95|66.5|0.0|||FM94_1|412|WMO-81682|4.0\n"
        point = next(p for p in s.points() if p["point_id"] == "N2C")

        def read(lines):
            return list(parse((head + lines).encode(), point, "BRM00081682", NOW - timedelta(days=1), NOW))

        dry = read(row)[0]
        self.assertEqual(dry["duration_minutes"], 60)
        self.assertEqual(dry["values"]["precipitation_mm"], 0)
        self.assertEqual(dry["interval_start"], "2025-12-31T22:00:00Z")
        self.assertEqual(read(row.replace("0.0", "1.8"))[0]["values"]["precipitation_mm"], 1.8)
        for value in ("||", "0.0|T|", "0.0||Q", "-1||", "NaN||"):
            self.assertEqual(read(row.replace("0.0||", value)), [])
        for old, new in [("23:00", "23:30"), ("FM94_1", "FM15"), ("66.5", "155"), ("WMO-81682", "WMO-00000")]:
            self.assertEqual(read(row.replace(old, new)), [])
        with self.assertRaises(ValueError):
            read(row + row)

    def test_ghcnh_new_year_and_daily_reuse(self):
        from .ghcnh import capture
        with TemporaryDirectory() as tmp:
            urls = []

            def fetch(url):
                urls.append(url)
                return b"STATION|DATE\n", "unused", NOW

            summary = capture(Path(tmp), fetch, lambda: NOW)
            self.assertEqual(len(urls), 6)
            self.assertIn("/2025/", urls[0])
            self.assertIn("/2026/", urls[1])
            self.assertEqual(summary, capture(Path(tmp), fetch, lambda: NOW + timedelta(hours=7)))
            self.assertEqual(len(urls), 6)
