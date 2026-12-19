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
        self.assertEqual(sorted(Counter(p["region"] for p in sites).values()), [14]*5)
        self.assertEqual(len(set(p["point_id"] for p in sites+s.points())), 100)
        self.assertEqual(len({(p["latitude"], p["longitude"]) for p in sites}), 70)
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
        self.assertEqual((t["dry"],t["wet"],t["trace"],t["missing"]), (2,1,1,1676))
        self.assertEqual((t["reported"],t["unique_hours"],t["from_archive"]), (4,3,1))
        self.assertEqual((t["active"],t["largest_share_pct"]), (2,75))
        self.assertEqual(r["720"]["total"]["reported"],5)
        self.assertEqual(t["gaps"]["rejected"], 1)
        self.assertEqual(t["gaps"]["no_report"], 1675)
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
        self.assertEqual(r["24"]["total"]["missing"],1680)
        self.assertIsNone(r["24"]["total"]["largest_share_pct"])
        self.assertEqual(r["24"]["total"]["dry"],0)
        self.assertIn("0 de 70",coverage.markdown(r))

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
            self.assertEqual(m["records"],20*2*30)
            self.assertEqual(m["panel_file"], "cemaden.csv")
            self.assertEqual(m["points"],20)

    def test_classifying_simultaneous_gaps(self):
        self.batch("inmet-wis2-02.json", [(0,None,{}),(1,0,{}),(2,None,{"bad":1})])
        r = coverage.report(self.root,NOW)
        self.assertEqual(r["24"]["total"]["gaps"],
                         {"missing_field":1, "empty":0, "rejected":1, "no_report":1677})
        self.assertEqual(sum(i["missing"] for i in r["hourly"]),1679)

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
