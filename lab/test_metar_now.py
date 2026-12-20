"""Boletins sintéticos brasileiros. A suíte não usa rede nem chave."""
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

from . import metar_now as metar, sources


TARGET = datetime(2026,12,20,16,tzinfo=sources.UTC)
NOW = TARGET+timedelta(minutes=6)
PANEL = [site for site in sources.points() if site["station_id"] in
         ("SBEG", "SBRF", "SBBR", "SBGL", "SBCT")]


def bulletin(wx="", site=PANEL[0]):
    weather = wx+" " if wx else ""
    name = site["station_id"]
    row = dict(icaoId=name, obsTime=int(TARGET.timestamp()), reportTime=sources.iso(TARGET),
               receiptTime="2026-12-20T15:50:55.413Z", metarType="METAR", qcField=0,
               lat=site["latitude"], lon=site["longitude"], elev=site["altitude_m"],
               rawOb=f"METAR {name} 201600Z 32007KT 290V010 9999 {weather}SCT020 30/24 Q1011")
    if wx:
        row["wxString"] = wx
    return row


def read(*rows):
    return metar.observations(list(rows),PANEL,TARGET,NOW)


class MetarNowTests(TestCase):
    def test_local_precipitation(self):
        for wx in ("-RA","+TSRA","SHRA BR","FZDZ","SN","RASN","-SHRAGS","+FC RA","TSRA VCTS"):
            with self.subTest(wx=wx):
                self.assertEqual(read(bulletin(wx)),{"SBEG": True})
        self.assertEqual(read(bulletin(),bulletin("RA",PANEL[1])),{"SBEG":False,"SBRF":True})

    def test_complete_dry_and_trend(self):
        for wx in ("","BR","TS","FG"):
            self.assertEqual(read(bulletin(wx)),{"SBEG":False})
        for text in (" TEMPO +RA"," BECMG TSRA", " RMK RAB15", " NOSIG="):
            r = bulletin()
            r["rawOb"] += text
            self.assertEqual(read(r), {"SBEG":False})
        r = bulletin()
        r["rawOb"] = r["rawOb"].replace("9999 SCT020","CAVOK")
        self.assertEqual(read(r),{"SBEG":False})

    def test_vicinity_history_or_missing_omitted(self):
        for wx in ("VCSH","VCTS","VCRA","VCTS BR", "RETSRA", "RERA", "//", "UNKNOWN"):
            with self.subTest(wx=wx):
                self.assertEqual(read(bulletin(wx)),{})
        r = bulletin()
        for raw in ("", "METAR SBEG 201600Z NIL", r["rawOb"]+" RERA", r["rawOb"]+" RMK PWINO",
                    r["rawOb"].replace("32007KT","AUTO 32007KT"),
                    r["rawOb"].replace(" SCT020",""), r["rawOb"][:-6],
                    r["rawOb"].replace("9999","////"), r["rawOb"]+" $"):
            self.assertEqual(read(dict(r,rawOb=raw)),{})
        self.assertEqual(read(dict(r,wxString="RA")),{})
        self.assertEqual(read(dict(bulletin("RA"),wxString=None)),{})
        self.assertEqual(read(),{})

    def test_no_duplicate_or_conflicting_report(self):
        r = bulletin()
        self.assertEqual(read(r,r),{})
        self.assertEqual(read(r,bulletin("RA"),r,bulletin("DZ",PANEL[1])),{"SBRF":True})
        self.assertEqual(read(r,dict(r,obsTime=r["obsTime"]-3600)),{"SBEG":False})

    def test_identity_source_location_and_quality(self):
        r=bulletin()
        for key, bad in (("lat",0), ("lon",20), ("lat",float("nan")), ("elev",2000),
                         ("metarType","SPECI"), ("source","unverified"), ("qcField",None),
                         ("qcField",1), ("qcField",False), ("icaoId","SBBR"), ("error","bad")):
            with self.subTest(key=key):
                self.assertEqual(read(dict(r,**{key:bad})),{})

    def test_nominal_hour_exact_and_receipt_window(self):
        r = bulletin()
        for key, value in (("obsTime",r["obsTime"]+1),("reportTime","2026-12-20T16:00:01Z"),
                           ("receiptTime","2026-12-20T15:44:59.999Z"),
                           ("receiptTime","2026-12-20T16:06:00.001Z"),
                           ("receiptTime","2026-12-20T16:02:00"),
                           ("rawOb",r["rawOb"].replace("201600Z","201559Z"))):
            with self.subTest(key=key):
                self.assertEqual(read(dict(r,**{key:value})),{})
        for value in ("2026-12-20T15:45:00Z",sources.iso(NOW)):
            self.assertEqual(read(dict(r,receiptTime=value)),{"SBEG":False})
        self.assertEqual(metar.observations([r],PANEL,TARGET,TARGET-timedelta(seconds=1)),{})
        for t in (TARGET.replace(tzinfo=None),TARGET.replace(minute=1),TARGET.replace(microsecond=1)):
            with self.assertRaises(ValueError):
                metar.observations([r],PANEL,t,NOW)

    @patch.object(metar,"urlopen")
    def test_one_public_batch_only(self,open_url):
        response = open_url.return_value.__enter__.return_value
        response.status = 200
        response.geturl.return_value = sources.url_for("awc",PANEL,2)
        response.read.return_value = b"[]"
        self.assertEqual(metar.fetch(PANEL),[])
        open_url.assert_called_once()
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url,"https://aviationweather.gov/api/data/metar?"
                         "ids=SBEG,SBRF,SBBR,SBGL,SBCT&hours=2&format=json")
        self.assertIsNone(request.get_header("Authorization"))
        for invalid in ([],PANEL+PANEL[:1],PANEL[:1]*2,[dict(PANEL[0],station_id="SBBB,SBCT")]):
            with self.assertRaises(ValueError):
                metar.fetch(invalid)
        open_url.assert_called_once()

    @patch.object(metar,"urlopen")
    def test_errors_never_become_dry(self,open_url):
        response = open_url.return_value.__enter__.return_value
        response.geturl.return_value = sources.url_for("awc",PANEL,2)
        response.status = 204
        self.assertEqual(metar.fetch(PANEL),[])
        response.status = 200
        for payload in (b'{"error":"network"}',b'[{"lat":0,"lat":1}]',b'',b'['+b'0,'*400+b'0]'):
            response.read.return_value=payload
            with self.assertRaises(ValueError):
                metar.fetch(PANEL)
        response.geturl.return_value = "https://example.org"
        response.read.return_value=b'[]'
        with self.assertRaises(ValueError):
            metar.fetch(PANEL)
