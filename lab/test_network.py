from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from collections import Counter

from . import collect as c, coverage, sources as s

HOUR = c.HOUR
END = datetime(2026, 1, 1, 0, tzinfo=s.UTC)
NOW = END + 2*HOUR


class Network(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.site = s.stations()[0]
        self.cm = s.read_panel(s.CEMADEN)[0]

    def batch(self, name, records, date=NOW):
        kind, source, model, panel, site = {
            "inmet": ("inmet", "INMET", "automatic", s.STATIONS, self.site),
            "ghcnh": ("ghcnh", "NOAA-GHCNh", "GHCNh", s.STATIONS, self.site),
            "cemaden": ("cemaden", "CEMADEN", "pluviometro", s.CEMADEN, self.cm)
        }[name.split("-")[0]]
        sid = (site["inmet_id"] or site["wmo_id"]) if kind == "inmet" else site["station_id"]
        rows = []
        for age, mm, flags in records:
            t = END - age*HOUR
            row = s.station_record(site,source,sid,site["latitude"],site["longitude"],None,t,date)
            rows.append(dict(row, quality="partial", quality_flags=flags, model=model,
                             interval_start=s.iso(t-HOUR), duration_minutes=60,
                             values={"precipitation_mm": mm, "temperature_c": 20}))
        return c.save(self.root / date.strftime("%Y/%m/%d") / name, kind, rows, [], [], date, panel=panel)

    def test_layout(self):
        sites = list(coverage.panel().values())
        self.assertEqual(len({p["uf"] for p in sites}), 27)
        self.assertEqual(sorted(Counter(p["region"] for p in sites).values()), [14,14,14,24,24])
        self.assertEqual(len(set(p["point_id"] for p in sites+s.points())), 120)
        self.assertEqual(len({(p["latitude"], p["longitude"]) for p in sites}), 90)
        self.assertEqual(len({p["wigos_id"] for p in s.stations()}), 50)
        self.assertEqual(len({e for e in c.ENDS}), 30)
        self.assertEqual(len({e % 6 for e in c.ENDS if e > 66}), 6)

    def test_zero_trace_gaps_revisions_duplicates_and_cutoff(self):
        self.batch("inmet-wis2-01.json", [(0,2,{}),(1,None,{}),(2,.1,{}),(3,None,{"qc":1}),
                                       (24,2,{}),(720,3,{})], NOW-HOUR)
        self.batch("inmet-wis2-02.json", [(0,0,{})])
        self.batch("inmet-wis2-03.json", [(0,4,{})], NOW+HOUR)
        self.batch("ghcnh-gauges-00.json", [(0,2,{}),(1,.2,{}),(3,3,{})])
        self.batch("cemaden-02.json", [(0,0,{}),(-1,7,{})])
        r = coverage.report(self.root, NOW)
        t = r["24"]["total"]
        self.assertEqual((t["dry"],t["wet"],t["trace"],t["missing"]), (2,1,1,2156))
        self.assertEqual((t["reported"],t["unique_hours"],t["from_archive"]), (4,3,1))
        self.assertEqual((t["active"],t["largest_share_pct"]), (2,75))
        self.assertEqual(r["720"]["total"]["reported"],5)
        self.assertEqual(t["gaps"]["rejected"], 1)
        self.assertEqual(t["gaps"]["no_report"], 2155)
        self.assertEqual(sum(v["reported"] for v in r["hourly"]),4)
        self.assertEqual(len(r["hourly"]),48)
        self.assertIn("metade de uma rede",coverage.markdown(r))
        self.assertIn("Sem medida válida", coverage.markdown(r))

    def test_no_silent_success_on_corrupt_observations(self):
        self.batch("inmet-wis2-02.json", [(0,0,{})])
        next(self.root.rglob("*.gz")).write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            coverage.report(self.root,NOW)

    def test_empty_report_is_not_dry(self):
        r = coverage.report(self.root,NOW)
        self.assertEqual(r["24"]["total"]["missing"],2160)
        self.assertIsNone(r["24"]["total"]["largest_share_pct"])
        self.assertEqual(r["24"]["total"]["dry"],0)
        self.assertIn("0 de 90",coverage.markdown(r))

    def test_midnight_quota(self):
        prev = self.root / "2025/12/31/quota.json"
        c.atomic(prev, c.encode([{"cost": c.BUDGET-1, "time": int((END-HOUR).timestamp())}]))
        with self.assertRaises(RuntimeError):
            c.quota(self.root / "2026/01/01", 2, NOW)

    def test_recovery_limit(self):
        self.assertEqual(c.recovery_hours(self.root, lambda: NOW),26)
        with patch("lab.collect.verify", return_value={"errors": [],"records": 3, "requests": [
                {"valid_at":s.iso(END),"records":1},{"valid_at":s.iso(NOW),"records":0}]}):
            self.batch("inmet-wis2-01.json", [(0,0,{})])
            self.assertEqual(c.recovery_hours(self.root, lambda: NOW),9)
            self.assertEqual(c.recovery_hours(self.root, lambda: NOW+10*HOUR),15)

    def test_horizons_kept_for_new_points(self):
        def fake(product,batch,result,received):
            for p in batch:
                for h in range(1,73):
                    yield dict(point_id=p["point_id"], quality="ok", model=product,
                               valid_at=s.iso(NOW+h*HOUR), retrieved_at=s.iso(received))
        with patch("lab.sources.om_records",fake), patch("lab.collect.quota"):
            m = c.collect(self.root,"forecasts",72,fetch=lambda url: ({},"sha",NOW),
                          clock=lambda: NOW,panel=s.CEMADEN)
            self.assertEqual(m["records"],40*2*30)
            self.assertEqual(m["panel_file"], "cemaden.csv")
            self.assertEqual(m["points"],40)

    def test_classifying_simultaneous_gaps(self):
        self.batch("inmet-wis2-02.json", [(0,None,{}),(1,0,{}),(2,None,{"bad":1})])
        r = coverage.report(self.root,NOW)
        self.assertEqual(r["24"]["total"]["gaps"],
                         {"missing_field":1, "empty":0, "rejected":1, "no_report":2157})
        self.assertEqual(sum(i["missing"] for i in r["hourly"]),2159)

    def test_historical_wn3_all_panels_filter_recent_values(self):
        def history(url):
            self.assertIn("forecast_hours=0",url)
            self.assertIn(s.WN3,url)
            batch = []
            panel = panels.pop(0)
            for p in panel:
                batch.append({"latitude":p["latitude"],"longitude":p["longitude"],
                              "utc_offset_seconds":0,"hourly":{"time":["2026-01-01T01:00","2026-01-01T02:00"],
                              "precipitation_p50":[.2,10]},"hourly_units":{"precipitation_p50":"mm"}})
            return batch,"sha",NOW
        for panel in (s.STATIONS, s.CEMADEN):
            pts = s.read_panel(panel)
            panels = [pts[i:i+10] for i in range(0,len(pts),10)]
            with patch("lab.collect.quota"):
                m = c.collect(self.root,"hindcasts",6,fetch=history,clock=lambda: NOW,panel=panel)
            self.assertEqual(m["records"],len(pts))
            self.assertEqual(m["panel_file"],panel.name)
            self.assertEqual(m["errors"],[])
        self.assertEqual(len(list(self.root.rglob("hindcasts-*.json"))),2)

    def test_scheduled_recovery(self):
        from .rotation import decision, slot
        now = END + 9*HOUR
        self.assertEqual(slot(END).hour,19)
        self.assertEqual(slot(END).day,31)
        self.assertEqual(slot(now).hour,7)
        self.assertEqual(decision(self.root, now), (True,"recuperação de rodada atrasada"))
        folder = self.root / now.strftime("%Y/%m/%d")
        for suffix,panel in (("",s.POINTS),("-gauges",s.STATIONS),("-cemaden",s.CEMADEN)):
            row = dict(point_id="A",quality="ok",model="test",retrieved_at=s.iso(now))
            c.save(folder / f"forecasts{suffix}-09.json","forecasts",[row],[],[],now,panel=panel)
        self.assertFalse(decision(self.root,now+HOUR)[0])
        self.assertTrue(decision(self.root,now+6*HOUR)[0])
        c.atomic(folder/"quota.json", c.encode([{"time":now.timestamp(),"cost":7500}]))
        self.assertFalse(decision(self.root,now+6*HOUR)[0])

    def test_legacy_cemaden(self):
        from .science.archive import batches
        old = s.CEMADEN.parent / "panels/v1/cemaden.csv"
        self.assertEqual(len(s.read_panel(old)),20)
        path = self.root/"2026/01/01/cemaden-00.json"
        c.save(path,"cemaden",[],[],[],NOW,panel=old)
        files,panels = batches(self.root,END,NOW+HOUR,Counter())
        self.assertEqual(len(files["cemaden"]),1)
        self.assertEqual(panels[s.digest(old.read_bytes())],"cemaden.csv")

    def test_retrospective_recovery_preserves_issuance_and_prevents_duplicates(self):
        from .recover import recover
        first = self.cm
        src = self.root/"2026/01/01/hindcasts-cemaden-02.json"
        error = {"reason":"URLError","product":"history","points":[first["point_id"]]}
        c.save(src,"hindcasts",[],[],[error],NOW,panel=s.CEMADEN)
        before = src.read_bytes()
        later = NOW+3*HOUR
        def recoverable(url):
            self.assertIn("forecast_hours=0",url)
            return {"latitude":first["latitude"],"longitude":first["longitude"],
                    "utc_offset_seconds":0,"hourly":{"time":[s.iso(NOW+i*HOUR)[:-1] for i in range(-8,4)],
                    "precipitation_p50":[0]*12},"hourly_units":{"precipitation_p50":"mm"}},"sha",later
        results = recover(self.root,recoverable,lambda:later)
        self.assertEqual(results[0]["records"],6)
        self.assertEqual(results[0]["decision_at"],s.iso(later))
        self.assertEqual(recover(self.root,recoverable,lambda:later+HOUR),[])
        self.assertEqual(before,src.read_bytes())
        self.assertEqual(results[0]["requests"][0]["original_manifest_sha256"],s.digest(before))
        data = list(c.read(next(self.root.rglob("hindcasts-recovered-*.jsonl.gz"))))
        self.assertTrue(all(d["kind"]=="hindcast" and d["valid_at"]<s.iso(NOW) for d in data))

    def test_never_recover_future_predictions_or_throttled_sources(self):
        from .recover import recover
        error = {"reason":"HTTP 429","product":"history","points":[self.cm["point_id"]]}
        c.save(self.root/"2026/01/01/hindcasts-cemaden-02.json","hindcasts",[],[],[error],NOW,panel=s.CEMADEN)
        self.assertEqual(recover(self.root,lambda _: self.fail(),lambda:NOW),[])
