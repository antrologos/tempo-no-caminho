"""Regressões com boletins INMET artificiais gerados por ecCodes. Não usam rede."""
from datetime import datetime, timedelta, timezone
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from . import inmet_live as live
from . import sources as s
from .collect import read, save

END = datetime(2026, 12, 19, 4, tzinfo=timezone.utc)
NOW = END + timedelta(minutes=35)
SITE = dict(wmo_id="86715", inmet_id="A001", point_id="DF", region="Centro-Oeste",
            wigos_id="0-76-0-5300108000000001",
            latitude=-15.78944, longitude=-47.92583, altitude_m=1161.0, station_id="BRM00086715")


def bulletin(**overrides):
    """Sequências 301150 e 307091 com o mesmo padrão de replicação do nó br-inmet."""
    import eccodes as ec
    handle = ec.codes_bufr_new_from_samples("BUFR4")
    try:
        ec.codes_set(handle, "bufrHeaderCentre", overrides.pop("bufrHeaderCentre", 43))
        ec.codes_set(handle, "masterTablesVersionNumber", 33)
        ec.codes_set(handle, "numberOfSubsets", 1)
        ec.codes_set(handle, "observedData", 1)
        ec.codes_set(handle, "dataCategory", 0)
        ec.codes_set_array(handle, "inputShortDelayedDescriptorReplicationFactor",
                           [1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 1, 0, 1])
        ec.codes_set_array(handle, "unexpandedDescriptors", [301150, 307091])
        ec.codes_set(handle, "unpack", 1)
        fields = {
            "year": 2026, "month": 12, "day": 19, "hour": 4, "minute": 0,
            "stationOrSiteName": "TESTE", "blockNumber": 86, "stationNumber": 715,
            "wigosIdentifierSeries": 0, "wigosIssuerOfIdentifier": 76, "wigosIssueNumber": 0,
            "wigosLocalIdentifierCharacter": "5300108000000001",
            "latitude": SITE["latitude"], "longitude": SITE["longitude"],
            "heightOfStationGroundAboveMeanSeaLevel": SITE["altitude_m"],
            "#1#airTemperature": 294.45, "#1#dewpointTemperature": 289.65,
            "#1#relativeHumidity": 75, "#2#timePeriod": -10, "#1#windSpeed": 1.9,
            "#3#timePeriod": -10, "#1#maximumWindGustSpeed": 1.5,
            "#4#timePeriod": -60, "#2#maximumWindGustSpeed": 5.5,
            "#8#timePeriod": -60, "totalPrecipitationOrTotalWaterEquivalent": 0.2,
        }
        for key, value in (fields | overrides).items():
            if value is None:
                ec.codes_set_missing(handle, key)
            else:
                ec.codes_set(handle, key, value)
        ec.codes_set(handle, "pack", 1)
        return ec.codes_get_message(handle)
    finally:
        ec.codes_release(handle)


class LocatorTests(unittest.TestCase):
    def test_station_url(self):
        t = END.astimezone(timezone(timedelta(hours=-3)))
        self.assertEqual(live.url(SITE, t), live.BASE + "WIGOS_0-20000-0-86715_20261219T040000.bufr4")
        for t in (NOW, END.replace(tzinfo=None)):
            with self.assertRaises(ValueError):
                live.url(SITE, t)
        with self.assertRaises(ValueError):
            live.url(dict(SITE, wmo_id="86715/extra"), END)


@unittest.skipUnless(find_spec("eccodes"), "instale eccodes para os testes BUFR")
class StationTests(unittest.TestCase):
    def test_units_and_identity(self):
        row = live.parse(bulletin(), SITE, END, NOW)
        self.assertEqual(row["source"], "INMET")
        self.assertEqual(row["station_id"], "A001")
        self.assertEqual(row["wmo_id"], "86715")
        self.assertEqual(row["wigos_id"], SITE["wigos_id"])
        self.assertEqual(row["distribution"], "WIS2")
        self.assertEqual(row["bufr_centre"], 43)
        self.assertEqual(row["dataset"], "urn:wmo:md:br-inmet:synop")
        self.assertEqual(row["interval_start"], s.iso(END - live.HOUR))
        self.assertEqual(row["valid_at"], s.iso(END))
        self.assertEqual(row["retrieved_at"], s.iso(NOW))
        self.assertEqual(row["wind_average_minutes"], 10)
        self.assertEqual(row["quality"], "ok")
        self.assertEqual(row["values"], {"precipitation_mm": .2, "gust_kmh": 19.8,
                                        "temperature_c": 21.3, "dew_point_c": 16.5,
                                        "relative_humidity_pct": 75, "wind_speed_kmh": 6.84})

    def test_wrong_period_omitted(self):
        payload = bulletin(**{"#4#timePeriod": -10, "#8#timePeriod": -360})
        row = live.parse(payload, SITE, END, NOW)
        self.assertEqual(row["quality"], "partial")
        self.assertIsNone(row["values"]["gust_kmh"])
        self.assertIsNone(row["values"]["precipitation_mm"])
        self.assertEqual(row["values"]["temperature_c"], 21.3)

    def test_zero_missing_trace(self):
        for raw, expected in [(None, None), (-.1, None), (0, 0), (27.4, 27.4)]:
            value = bulletin(totalPrecipitationOrTotalWaterEquivalent=raw)
            row = live.parse(value, SITE, END, NOW)
            self.assertEqual(row["values"]["precipitation_mm"], expected)

    def test_rejections(self):
        for data in (b"", bulletin()[:-4], bulletin(stationNumber=716), bulletin(latitude=-12),
                     bulletin(wigosIssuerOfIdentifier=77), bulletin(bufrHeaderCentre=98),
                     bulletin(minute=30), bulletin(hour=3), bulletin(heightOfStationGroundAboveMeanSeaLevel=900)):
            with self.assertRaises(ValueError):
                live.parse(data, SITE, END, NOW)
        with self.assertRaises(ValueError):
            live.parse(bulletin(), SITE, END, END - timedelta(seconds=1))

    def test_capture_http_and_idempotence(self):
        data = bulletin()
        calls = []

        def fetch(url):
            calls.append(url)
            if url.endswith("T040000.bufr4"):
                return data, s.digest(data), NOW
            raise HTTPError(url, 404, "ainda sem arquivo", {}, None)

        with TemporaryDirectory() as temp:
            root = Path(temp)
            m = live.capture(root, [SITE], 2, fetch=fetch, clock=lambda: NOW)
            m2 = live.capture(root, [SITE], 2, fetch=fetch, clock=lambda: NOW)
            self.assertEqual(m, m2)
            self.assertEqual(len(calls), 2)
            self.assertEqual(m["records"], 1)
            self.assertEqual(m["license"], live.LICENSE)
            self.assertEqual(m["panel_file"], "stations.csv")
            self.assertEqual(m["requests"][1]["status"], 404)
            self.assertEqual(m["errors"], [])
            row, = read(next(root.rglob("*.jsonl.gz")))
            self.assertEqual(row["values"]["precipitation_mm"], .2)

    def test_recovery_reuses_overlap_and_prioritizes_missing_files(self):
        # Leitura de 04h incompleta e de 03h ainda não publicada. Preservar
        # as revisões recentes e nunca substituir zero ou ignorar um veto.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            def report(hour, **changes):
                return live.parse(bulletin(hour=hour, **changes), SITE,
                                  END.replace(hour=hour), NOW)
            rain = "totalPrecipitationOrTotalWaterEquivalent"
            rows = [report(0, **{rain: 0}), report(1, qualityInformationAwsData=1),
                    report(2, **{rain: None}), report(4, **{rain: None})]
            requests = [dict(wmo_id=SITE["wmo_id"], valid_at=s.iso(END.replace(hour=h)),
                             records=int(h != 3)) for h in range(5)]
            requests[3]["status"] = 404
            save(root/"2026/12/19/inmet-wis2-04.json", "inmet", rows, requests, [], NOW,
                 panel=s.STATIONS)

            def at(hour):
                return NOW.replace(hour=hour)

            def fetch(link):
                hour = int(link.split("T")[-1][:2])
                data = bulletin(hour=hour)
                return data, s.digest(data), at(10)
            live.capture(root, [SITE], hours=5, fetch=fetch, clock=lambda: at(10))
            def later(link):
                hour = int(link.split("T")[-1][:2])
                data = bulletin(hour=hour)
                return data, s.digest(data), at(11)
            result = live.capture(root, [SITE], hours=5, fetch=later, clock=lambda: at(11))
            self.assertEqual(result["errors"], [])
            self.assertEqual(result["records"], 5)
            reqs = result["requests"]
            self.assertEqual([req["valid_at"] for req in reqs],
                             [s.iso(END.replace(hour=h)) for h in (11, 10, 3, 2, 4)])
            self.assertEqual(sum(req.get("recovery", False) for req in reqs), 3)
            series = list(read(root/"2026/12/19/inmet-wis2-11.jsonl.gz"))
            self.assertTrue(all(r["values"]["precipitation_mm"] == .2 for r in series))
            self.assertEqual(live._jobs(root, [SITE], 5, END.replace(hour=12), at(12)),
                             [(SITE, END.replace(hour=h)) for h in (12, 11, 10, 9, 8)])

    def test_throttling(self):
        def refuse(url):
            raise HTTPError(url, 429, "aguarde", {}, None)

        with TemporaryDirectory() as temp:
            m = live.capture(Path(temp), [SITE], 30, fetch=refuse, clock=lambda: NOW)
            self.assertEqual(len(m["errors"]), live.WORKERS)
            self.assertEqual(m["records"], 0)
            self.assertTrue(all(error["reason"] == "HTTP 429" for error in m["errors"]))

    def test_transient_failure(self):
        data = bulletin()
        delays = []

        def fetch(url):
            if not delays:
                raise HTTPError(url, 503, "indisponível", {}, None)
            return data, s.digest(data), NOW

        with TemporaryDirectory() as temp:
            m = live.capture(Path(temp), [SITE], 1, fetch=fetch, clock=lambda: NOW, pause=delays.append)
            self.assertEqual(delays, [1])
            self.assertEqual(m["errors"], [])
            self.assertEqual(m["requests"][0]["attempts"], 2)
            self.assertEqual(m["records"], 1)

    def test_persistent_failure(self):
        calls = []

        def fetch(url):
            calls.append(url)
            raise HTTPError(url, 503, "indisponível", {}, None)

        with TemporaryDirectory() as temp:
            m = live.capture(Path(temp), [SITE], 30, fetch=fetch, clock=lambda: NOW, pause=lambda _: None)
            self.assertEqual(len(m["errors"]), live.WORKERS)
            self.assertEqual(len(calls), live.WORKERS * (1 + len(live.RETRY)))
            self.assertEqual(m["records"], 0)

    def test_deadline(self):
        def fetch(url):
            self.fail("não iniciar consulta após o prazo")

        with TemporaryDirectory() as temp, patch.object(live, "BUDGET_SECONDS", 0):
            m = live.capture(Path(temp), [SITE], 8, fetch=fetch, clock=lambda: NOW)
            self.assertEqual(m["records"], 0)
            self.assertEqual(m["errors"], [{"reason": "limite da coleta", "pending": 8}])

    def test_quality_flags(self):
        for k in ("qualityInformationAwsData", "internalMeasurementStatusInformationAws"):
            row = live.parse(bulletin(**{k: 1}), SITE, END, NOW)
            self.assertEqual(row["quality_flags"][k], 1)
            self.assertEqual(row["quality"], "missing")
            self.assertTrue(all(v is None for v in row["values"].values()))

    def test_cross_midnight_and_delay(self):
        # Às 04h24 UTC, o ciclo das 04h ainda fica para a próxima execução.
        clock = END + timedelta(minutes=24)
        expected = [END - i * live.HOUR for i in range(1, 9)]
        messages = {live.url(SITE, t): bulletin(day=t.day, hour=t.hour) for t in expected}

        def fetch(url):
            data = messages[url]
            return data, s.digest(data), clock

        with TemporaryDirectory() as temp:
            root = Path(temp)
            m = live.capture(root, [SITE], 8, fetch=fetch, clock=lambda: clock)
            self.assertEqual(m["errors"], [])
            self.assertEqual(m["records"], 8)
            rows = list(read(next(root.rglob("*.jsonl.gz"))))
            self.assertEqual([r["valid_at"] for r in rows], [s.iso(t) for t in expected])
            self.assertEqual([r["interval_start"] for r in rows], [s.iso(t-live.HOUR) for t in expected])
