"""Ensaios offline da matriz de dias e horas do Mapa Interativo."""
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from urllib.error import HTTPError

from . import cemaden as cm
from . import sources as s
from .collect import read

FIRST = datetime(2026, 12, 31, 23, tzinfo=s.UTC)
NOW = FIRST + 95 * cm.HOUR


def sample(point):
    dates, amounts, hours = [], [], []
    for i in range(96):
        dt = FIRST + i * cm.HOUR
        day = dt.strftime("%d/%m/%Y")
        if day not in dates:
            dates.append(day)
            amounts.append([None] * 96)
        hours.append(f"{dt.hour}h")
        amounts[-1][i] = 0.0
    amounts[1][1] = 2.3
    return {"datas": dates, "horarios": hours, "acumulados": amounts,
            "estacao": {"idEstacao": int(point["point_id"][2:]), "codEstacao": point["station_id"],
                        "idRede": {"sigla": "CEMADEN", "idRede": 11}, "status": "ENABLED",
                        "idTipoestacao": {"idTipoestacao": 1},
                        "idMunicipio": {"uf": point["uf"], "codibge": int(point["codibge"])},
                        "latitude": point["latitude"], "longitude": point["longitude"]}}


class Cemaden(unittest.TestCase):
    def setUp(self):
        self.point = cm.points()[0]
        self.body = sample(self.point)

    def test_stations(self):
        panel = cm.points()
        self.assertEqual(len(panel), 20)
        self.assertEqual(len({p["uf"] for p in panel}), 19)
        self.assertTrue({"AC", "RR"}.issubset(p["uf"] for p in panel))

    def test_utc_and_missing(self):
        self.body["acumulados"][1][2:8] = [None, "-", -9999, True, float("nan"), 999]
        rows = list(cm.parse(self.body, self.point, NOW))
        self.assertEqual(len(rows), 94)
        self.assertEqual(rows[0]["values"]["precipitation_mm"], 0.0)
        r = rows[1]
        self.assertEqual(r["values"]["precipitation_mm"], 2.3)
        self.assertEqual(r["interval_start"], "2026-12-31T23:00:00Z")
        self.assertEqual(r["valid_at"], "2027-01-01T00:00:00Z")
        self.assertEqual(r["duration_minutes"], 60)
        self.assertEqual(r["station_id"], self.point["station_id"])
        self.assertEqual(r["observed_at"], r["valid_at"])
        self.assertTrue(r["provisional"])
        self.assertIsNone(r["station_altitude_m"])
        self.assertIsNone(r["elevation_delta_m"])
        self.assertEqual(r["distance_km"], 0)
        self.assertEqual(rows[2]["quality"], "missing")
        self.assertTrue(all(r["values"]["precipitation_mm"] is None for r in rows[2:8]))
        self.assertTrue(all(r["quality"] == "suspect" for r in rows[3:8]))
        self.assertEqual(rows[-1]["valid_at"], s.iso(NOW - cm.DELAY))

    def test_wrong_identity_and_dates(self):
        for change in [
            lambda d: d["estacao"].update(latitude=1.234),
            lambda d: d["estacao"].update(status="DISABLED"),
            lambda d: d["estacao"]["idRede"].update(idRede=5),
            lambda d: d["estacao"].update(codEstacao="errado"),
            lambda d: d["datas"].reverse(),
            lambda d: d["horarios"].__setitem__(5, "3h"),
            lambda d: d["acumulados"][2].__setitem__(1, 0),
            lambda d: d["acumulados"][0].pop(),
        ]:
            data = sample(self.point)
            change(data)
            with self.assertRaises(ValueError):
                list(cm.parse(data, self.point, NOW))
        with self.assertRaises(ValueError):
            list(cm.parse(self.body, self.point, NOW - cm.HOUR))

    def test_capture_and_delayed_revision(self):
        pts = {p["point_id"]: p for p in cm.points()}
        calls = []
        now = NOW

        def fetch(url):
            calls.append(url)
            point = pts["CM" + url.split("/")[-2]]
            data = sample(point)
            if now != NOW and point == self.point:
                data["acumulados"][1][1] = 3.1
            return data, "sha", now

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            m = cm.capture(root, fetch, lambda: now)
            self.assertEqual(m["records"], 20 * 94)
            self.assertEqual(m["panel_sha256"], s.digest(cm.PANEL.read_bytes()))
            cm.capture(root, fetch, lambda: now)
            self.assertEqual(len(calls), 20)
            now += cm.HOUR
            m = cm.capture(root, fetch, lambda: now)
            self.assertEqual(m["records"], 20 * 24 + 1)
            data = list(read(root / now.strftime("%Y/%m/%d/cemaden-%H.jsonl.gz")))
            self.assertEqual(data[0]["values"]["precipitation_mm"], 3.1)
            self.assertEqual(data[0]["retrieved_at"], s.iso(now))
            self.assertEqual(m["errors"], [])

    def test_stop_if_limited(self):
        calls = []

        def fetch(url):
            calls.append(url)
            raise HTTPError(url, 429, "limite", {}, None)

        with tempfile.TemporaryDirectory() as root:
            m = cm.capture(Path(root), fetch, lambda: NOW)
            self.assertEqual(len(calls), 1)
            self.assertEqual(m["records"], 0)
            self.assertEqual(m["errors"][0]["reason"], "HTTP 429")


if __name__ == "__main__":
    unittest.main()
