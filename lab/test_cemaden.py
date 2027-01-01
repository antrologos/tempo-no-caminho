"""Ensaios offline da matriz de dias e horas do Mapa Interativo."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch
from zoneinfo import ZoneInfo

from . import cemaden as cm
from . import sources as s
from .collect import read, save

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
        self.assertEqual(len(panel), 40)
        self.assertEqual(len({p["uf"] for p in panel}), 27)
        self.assertEqual(Counter(p["region"] for p in panel), cm.COUNTS)
        self.assertEqual({p["uf"] for p in panel[20:]},
                         set("AC AM AP PA RO RR TO AL BA CE MA PB PE PI RN SE".split()))
        self.assertEqual(len({p["station_id"] for p in panel}), len(panel))
        self.assertEqual(len({p["codibge"] for p in panel[20:]}), 20)
        self.assertEqual(s.read_panel(cm.INITIAL_PANEL), panel[:20])
        self.assertTrue(cm.PANEL.read_bytes().startswith(cm.INITIAL_PANEL.read_bytes()))
        for p in panel:
            self.assertIsNotNone(ZoneInfo(p["timezone"]))
        # Três lacunas do primeiro lote. São instrumentos próximos, com coordenadas
        # próprias. Jamais usar o ponto da outra rede como se fosse o seu.
        sensors = {p["point_id"]: p for p in panel}
        targets = {p["point_id"]: p for p in s.stations()}
        for sid, tid in (("CM17602","IN81924"), ("CM9723","IN81703"), ("CM18499","IN81953")):
            site = sensors[sid]
            distance = s.distance(targets[tid], site["latitude"], site["longitude"])
            self.assertGreater(distance, 0)
            self.assertLess(distance, 3)

    def test_cannot_change_existing_sensor(self):
        panel = cm.points()
        panel[0]["latitude"] += 0.001
        with patch.object(s, "read_panel", side_effect=[panel, s.read_panel(cm.INITIAL_PANEL)]):
            with self.assertRaisesRegex(ValueError, "cadastro original"):
                cm.points()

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
            self.assertEqual(m["records"], len(pts) * 94)
            self.assertEqual(m["panel_sha256"], s.digest(cm.PANEL.read_bytes()))
            cm.capture(root, fetch, lambda: now)
            self.assertEqual(len(calls), len(pts))
            now += cm.HOUR
            m = cm.capture(root, fetch, lambda: now)
            self.assertEqual(m["records"], len(pts) * 24 + 1)
            data = list(read(root / now.strftime("%Y/%m/%d/cemaden-%H.jsonl.gz")))
            self.assertEqual(data[0]["values"]["precipitation_mm"], 3.1)
            self.assertEqual(data[0]["retrieved_at"], s.iso(now))
            self.assertEqual(m["errors"], [])

    def test_first_hour_after_upgrade(self):
        pts = {p["point_id"]: p for p in cm.points()}
        original = s.read_panel(cm.INITIAL_PANEL)
        first = [r for p in original for r in cm.parse(sample(p), p, NOW)]

        def fetch(url):
            return sample(pts["CM" + url.split("/")[-2]]), "sha", NOW + cm.HOUR

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            save(root / NOW.strftime("%Y/%m/%d/cemaden-%H.json"), "cemaden", first,
                 [], [], NOW, panel=cm.INITIAL_PANEL)
            m = cm.capture(root, fetch, lambda: NOW + cm.HOUR)
            # Na fotografia inicial havia 94 horas liberadas. A mesma matriz uma hora
            # depois contém mais um valor elegível para cada novo instrumento.
            self.assertEqual(m["records"], 20*24 + 20*95)
            self.assertEqual(m["points"], 40)
            self.assertFalse(m["errors"])

    def test_catch_up_balances_new_and_old(self):
        order = cm._order(cm.points())
        self.assertEqual([p["region"] for p in order[1::4]], ["Norte"]*10)
        self.assertEqual([p["region"] for p in order[3::4]], ["Nordeste"]*10)
        self.assertEqual(order[::2], s.read_panel(cm.INITIAL_PANEL))

    def test_retry_service_unavailable_once(self):
        sites = {p["point_id"]: p for p in cm.points()}
        calls, pauses = [], []

        def fetch(url):
            calls.append(url)
            if len(calls) == 1:
                raise HTTPError(url, 503, "temporário", {}, None)
            return sample(sites["CM"+url.split("/")[-2]]), "sha", NOW

        with tempfile.TemporaryDirectory() as root:
            m = cm.capture(Path(root), fetch, lambda: NOW, pause=pauses.append)
        self.assertEqual(pauses, [2])
        self.assertEqual(len(calls), len(sites)+1)
        self.assertEqual(m["points"], len(sites))
        self.assertEqual(m["errors"], [])

    def test_transient_failure_stops_with_partial_result(self):
        calls = []

        def fetch(url):
            calls.append(url)
            if len(calls) == 1:
                return self.body, "sha", NOW
            raise TimeoutError()

        with tempfile.TemporaryDirectory() as root:
            m = cm.capture(Path(root), fetch, lambda: NOW, pause=lambda _: None)
        self.assertEqual(len(calls), 9)
        self.assertEqual(m["points"], 1)
        self.assertEqual(m["records"], 94)
        self.assertEqual(m["errors"][-1]["pending"], len(cm.points()) - 5)

    def test_budget_exhausted_before_next_fetch(self):
        with tempfile.TemporaryDirectory() as root, patch.object(cm, "BUDGET_SECONDS", 0):
            m = cm.capture(Path(root), fetch=lambda u: self.fail("sem orçamento"), clock=lambda: NOW)
        self.assertEqual(m["errors"][-1]["pending"], len(cm.points()))
        self.assertEqual(m["points"], 0)

    def test_http_stop_records_only_unattempted_sites(self):
        for extra, sites in ((False, cm._order(cm.points())), (True, cm.extra_points())):
            for status, index in ((401, 0), (403, 1), (429, 0), (429, len(sites)-1)):
                with self.subTest(extra=extra, status=status, index=index), tempfile.TemporaryDirectory() as root:
                    calls, pauses = [], []

                    def fetch(url):
                        calls.append(url)
                        if len(calls) == index + 1:
                            raise HTTPError(url, status, "bloqueio", {}, None)
                        return sample(sites[len(calls)-1]), "sha", NOW

                    m = cm.capture(Path(root), fetch, lambda: NOW, pause=pauses.append, extra=extra)
                    self.assertEqual(len(calls), index + 1)
                    self.assertEqual(pauses, [])
                    self.assertEqual(m["records"], index * 94)
                    expected = [{"station_id": sites[index]["station_id"], "reason": f"HTTP {status}"}]
                    if index < len(sites) - 1:
                        expected.append({"reason": "coleta interrompida", "pending": len(sites) - index - 1})
                    self.assertEqual(m["errors"], expected)


if __name__ == "__main__":
    unittest.main()
