from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from io import StringIO
import json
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

    def batch(self, name, records, date=NOW, *, point=None):
        kind, source, model, panel, site = {
            "inmet": ("inmet", "INMET", "automatic", s.STATIONS, self.site),
            "ghcnh": ("ghcnh", "NOAA-GHCNh", "GHCNh", s.STATIONS, self.site),
            "cemaden": ("cemaden", "CEMADEN", "pluviometro", s.CEMADEN, self.cm)
        }[name.split("-")[0]]
        if name.startswith("cemaden-extra-"):
            panel, site = s.EXTRA, s.read_panel(s.EXTRA)[0]
        if point is not None:
            site = point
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
        self.assertEqual(Counter(p["group"] for p in sites), {"original": 90, "extra": 60})
        self.assertEqual(sorted(Counter(p["region"] for p in sites).values()), [30]*5)
        for region in {p["region"] for p in sites}:
            self.assertEqual(Counter(p["network"] for p in sites if p["region"] == region),
                             {"INMET": 10, "Cemaden": 20})
        self.assertEqual(len(set(p["point_id"] for p in sites+s.points())), 180)
        self.assertEqual(len({(p["latitude"], p["longitude"]) for p in sites}), 150)
        self.assertEqual(len({p["wigos_id"] for p in s.stations()}), 50)
        self.assertEqual(c.ENDS, (*range(1, 25), *range(43, 49), *range(67, 73)))

    def test_zero_trace_gaps_revisions_duplicates_and_cutoff(self):
        self.batch("inmet-wis2-01.json", [(0,2,{}),(1,None,{}),(2,.1,{}),(3,None,{"qc":1}),
                                       (24,2,{}),(720,3,{})], NOW-HOUR)
        self.batch("inmet-wis2-02.json", [(0,0,{})])
        self.batch("inmet-wis2-03.json", [(0,4,{})], NOW+HOUR)
        self.batch("ghcnh-gauges-00.json", [(0,2,{}),(1,.2,{}),(3,3,{})])
        self.batch("cemaden-02.json", [(0,0,{}),(-1,7,{})])
        r = coverage.report(self.root, NOW)
        t = r["24"]["total"]
        self.assertEqual((t["dry"],t["wet"],t["trace"],t["missing"]), (2,1,1,3596))
        self.assertEqual((t["reported"],t["unique_hours"],t["from_archive"]), (4,3,1))
        self.assertEqual((t["active"],t["largest_share_pct"]), (2,75))
        self.assertEqual(r["720"]["total"]["reported"],5)
        self.assertEqual(t["gaps"]["rejected"], 1)
        self.assertEqual(t["gaps"]["no_report"], 3595)
        self.assertEqual(sum(v["reported"] for v in r["hourly"]),4)
        self.assertEqual(len(r["hourly"]),48)
        self.assertIn("metade de uma rede",coverage.markdown(r))
        self.assertIn("Sem medida válida", coverage.markdown(r))

    def test_no_silent_success_on_corrupt_observations(self):
        self.batch("inmet-wis2-02.json", [(0,0,{})])
        next(self.root.rglob("*.gz")).write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            coverage.report(self.root,NOW)

    def test_delayed_readings_count_only_when_valid_and_current(self):
        info = self.batch("inmet-wis2-01.json", [(0, 0, {}), (1, .2, {}), (2, None, {}),
                          (3, 2, {"qc":1}), (4, 0, {}), (30, .6, {})], NOW-HOUR)
        def attempt(age, **kwargs):
            return dict(wmo_id=self.site["wmo_id"], recovery=True, valid_at=s.iso(END-age*HOUR), **kwargs)
        info["requests"] = [attempt(age, records=1) for age in (0, 1, 2, 3, 4, 30)]
        info["requests"].append(attempt(5, records=0, status=404))
        info["errors"] = [attempt(6, reason="TimeoutError")]
        next(self.root.rglob("inmet-wis2-01.json")).write_bytes(c.encode(info))
        self.batch("inmet-wis2-02.json", [(1, None, {}), (4, .3, {})])
        self.batch("ghcnh-gauges-00.json", [(2, .1, {}), (3, .3, {})])
        r = coverage.report(self.root, NOW)
        self.assertEqual(r["24"]["total"]["from_recovery"], 1)
        self.assertEqual(r["720"]["total"]["from_recovery"], 2)
        self.assertEqual(r["720"]["total"]["from_archive"], 1)
        self.assertEqual(r["720"]["total"]["reported"], 4)
        self.assertEqual(r["checks"]["wis2_recovery_attempts"], 8)
        self.assertEqual(r["checks"]["wis2_recovery_not_found"], 1)
        self.assertEqual(r["checks"]["wis2_recovery_errors"], 1)
        self.assertIn("2 medidas de chuva válidas", coverage.markdown(r))

    def test_invalid_amount_allows_relay_but_quality_veto_blocks_it(self):
        self.batch("inmet-wis2-01.json", [(0, 600, {}), (1, -1, {}), (2, 600, {"qc":1})])
        self.batch("ghcnh-gauges-00.json", [(0, 0, {}), (1, .2, {}), (2, .3, {})])
        total = coverage.report(self.root, NOW)["24"]["total"]
        self.assertEqual((total["from_archive"], total["wet"], total["dry"]), (2, 1, 1))
        self.assertEqual(total["gaps"]["rejected"], 1)

    def test_empty_report_is_not_dry(self):
        r = coverage.report(self.root,NOW)
        self.assertEqual(r["24"]["total"]["missing"],3600)
        self.assertIsNone(r["24"]["total"]["largest_share_pct"])
        self.assertEqual(r["24"]["total"]["dry"],0)
        self.assertIn("0 de 150",coverage.markdown(r))

    def test_expanded_series_preserves_original_and_counts_each_site_once(self):
        self.batch("inmet-wis2-01.json", [(0, 0, {})])
        self.batch("cemaden-01.json", [(0, 2, {})])
        before = coverage.report(self.root, NOW)
        self.batch("cemaden-extra-01.json", [(0, 3, {}), (24, .1, {})], NOW-HOUR)
        self.batch("cemaden-extra-02.json", [(0, 0, {})])
        result = coverage.report(self.root, NOW)
        for window, n in (("24", 1), ("720", 2)):
            block = result[window]
            self.assertEqual(block["group"]["original"], before[window]["group"]["original"])
            self.assertEqual(block["group"]["extra"]["reported"], n)
            self.assertEqual(block["group"]["extra"]["unique_hours"], n)
            self.assertEqual(block["group"]["original"]["unique_hours"], 1)
            self.assertEqual(block["group"]["extra"]["expected"], 60*int(window))
            self.assertEqual(block["group"]["extra"]["dry"], 1)
            self.assertEqual(set(block["network"]), {"INMET", "Cemaden"})
            self.assertEqual(block["network"]["Cemaden"]["reported"], 1+n)
            for field in ("network", "group", "region", "uf"):
                for metric in ("reported", "missing", "expected", "dry", "wet", "trace"):
                    self.assertEqual(sum(g[metric] for g in block[field].values()), block["total"][metric])
        self.assertEqual(len(result["hourly"]), 48)
        self.assertEqual(sum(item["reported"] for item in result["hourly"]), 3)
        doc = coverage.markdown(result)
        self.assertIn("Painel original | 2/90 | 2/2160", doc)
        self.assertIn("Ampliação | 1/60 | 1/1440", doc)
        self.assertIn("Ampliação | 1/60 | 2/43200", doc)

    def test_wrong_site_group_or_coordinates_cannot_move_an_observation(self):
        self.batch("cemaden-extra-01.json", [(0, 1, {})], point=self.cm)
        with self.assertRaises(ValueError):
            coverage.report(self.root, NOW)
        # Não misturar a primeira falha com o teste de coordenadas.
        self.root = self.root / "other"
        changed = dict(s.read_panel(s.EXTRA)[0], longitude=10.)
        self.batch("cemaden-extra-02.json", [(0, 1, {})], point=changed)
        with self.assertRaises(ValueError):
            coverage.report(self.root, NOW)

    def test_start_anchors_end_even_if_report_crosses_an_hour(self):
        by_region = {site["region"]: site for site in s.stations()}
        for i, site in enumerate(by_region.values()):
            self.batch(f"inmet-wis2-{i:02d}.json", [(1, 1, {}), (0, 0, {})], point=site)
        args = ["coverage", "--data", str(self.root), "--output", str(self.root),
                "--start", "2025-12-31T22:59:00-03:00"]
        with patch("sys.argv", args), patch.object(s, "now", return_value=NOW), redirect_stdout(StringIO()):
            coverage.main()
        result = json.loads((self.root / "coverage.json").read_bytes())
        self.assertEqual(result["start"], "2026-01-01T01:59:00Z")
        self.assertEqual(result["end"], "2025-12-31T23:00:00Z")
        self.assertEqual(result["cutoff"], s.iso(NOW))
        self.assertEqual(result["24"]["total"]["wet"], 5)
        self.assertEqual(result["24"]["total"]["dry"], 0)

    def test_invalid_start(self):
        for start in ("inválido", "2026-01-01T01:59:00", s.iso(NOW + HOUR)):
            with self.subTest(start=start), patch("sys.argv", ["coverage", "--start", start]), \
                    patch.object(s, "now", return_value=NOW), redirect_stderr(StringIO()), \
                    self.assertRaises(SystemExit) as err:
                coverage.main()
            self.assertEqual(err.exception.code, 2)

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
            self.assertEqual(c.recovery_hours(self.root, lambda: NOW),5)
            self.assertEqual(c.recovery_hours(self.root, lambda: NOW+10*HOUR),15)

    def test_delayed_only_does_not_expand_next_poll(self):
        self.batch("inmet-wis2-01.json", [(0, 1, {})])
        self.batch("inmet-wis2-02.json", [(20, 0, {})])
        late = {"valid_at": s.iso(END-20*HOUR), "records": 1, "recovery": True}
        regular = {"valid_at": s.iso(END), "records": 1}
        with patch("lab.collect.verify", side_effect=[
                {"errors": [], "records": 1, "requests": [late]},
                {"errors": [], "records": 1, "requests": [regular]}]):
            self.assertEqual(c.recovery_hours(self.root, lambda: NOW), 5)

    def test_forecast_retry_charges_both_attempts_and_preserves_the_round(self):
        from urllib.error import URLError
        def fake(product, batch, result, received):
            for p in batch:
                yield dict(point_id=p["point_id"], quality="ok", model=product,
                           valid_at=s.iso(NOW+HOUR), retrieved_at=s.iso(received))
        calls = []
        def intermittent(url):
            calls.append(url)
            if len(calls) in (3, 5):
                raise URLError("network")
            return {}, "sha", NOW
        quota = c.quota
        def charged(directory, cost, now):
            quota(directory, cost, now, pause=lambda seconds: None)
        with patch("lab.collect.quota",charged), patch("lab.sources.om_records", fake), patch("lab.collect.time.sleep"), \
             patch("lab.sources.now", return_value=NOW):
            result = c.collect(self.root, "forecasts", 72, fetch=intermittent, clock=lambda: NOW)
        self.assertEqual(len(calls), 7)
        self.assertEqual(calls[2], calls[3])
        self.assertEqual(result["requests"][2]["retry_after"], "URLError")
        self.assertEqual(len(result["errors"]), 1)
        path = self.root / NOW.strftime("%Y/%m/%d/quota.json")
        self.assertEqual(sum(r["cost"] for r in json.loads(path.read_bytes())), 4*45 + 3*122)
        c.atomic(path,c.encode([{"time":NOW.timestamp()-7200,"cost":7000}]))
        self.assertFalse(c.retry_room(self.root,NOW,s.POINTS,"forecast",0))

    def test_forecast_never_retries_429(self):
        from urllib.error import HTTPError
        calls = []
        def denied(url):
            calls.append(url)
            raise HTTPError(url, 429, "limit", {}, None)
        result = c.collect(self.root,"forecasts",72,fetch=denied,clock=lambda:NOW)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["errors"][0]["reason"], "HTTP 429")

    def test_station_hours_without_additional_requests(self):
        def fake(product, batch, result, received):
            model = "ecmwf_ifs" if product == "forecast" else "ensemble_gfs_seamless"
            for p in batch:
                for h in range(1, 73):
                    yield dict(point_id=p["point_id"], quality="ok", model=model,
                               values={"precipitation_mm": h},
                               valid_at=s.iso(NOW+h*HOUR), retrieved_at=s.iso(received))
        for panel in (s.STATIONS, s.CEMADEN, s.POINTS, s.EXTRA):
            with self.subTest(panel=panel.name), patch("lab.sources.om_records", fake), \
                    patch("lab.collect.quota") as charge:
                root = self.root / panel.stem
                # O lote do INMET atravessa uma hora cheia. +1 já venceu,
                # mas a janela adicional ainda deve ser relativa ao início.
                received = NOW+HOUR if panel == s.STATIONS else NOW
                start = iter([NOW])
                m = c.collect(root, "forecasts", 72, fetch=lambda url: ({}, "sha", received),
                              clock=lambda: next(start, received), panel=panel)
                sites = s.read_panel(panel)
                station_panel = panel in (s.STATIONS, s.CEMADEN)
                products = ("forecast",) if panel == s.EXTRA else ("forecast", "ensemble")
                expected_urls = [s.url_for(k, sites[i:i+10], 72) for k in products
                                 for i in range(0, len(sites), 10)]
                self.assertEqual([r["url"] for r in m["requests"]], expected_urls)
                self.assertEqual([call.args[1] for call in charge.call_args_list],
                                 [c.COST[k] for k in products for _ in range(len(sites)//10)])
                hours = set(c.ENDS if station_panel else range(1, 73))
                if panel == s.STATIONS:
                    hours.remove(1)
                extra = set(range(13, 19)) if station_panel else set()
                self.assertEqual(m["records"], len(sites)*len(products)*len(hours))
                self.assertEqual((m["panel_file"], m["points"]), (panel.name, len(sites)))
                rows = list(c.read(next(root.rglob("*.jsonl.gz"))))
                for model in m["models"]:
                    values = {r["values"]["precipitation_mm"]: r for r in rows
                              if r["model"] == model and r["point_id"] == sites[0]["point_id"]}
                    self.assertEqual(set(values), hours)
                    self.assertEqual({h for h, r in values.items() if r.get("operational_only")}, extra)
                    if station_panel and model == "ecmwf_ifs":
                        self.assertEqual(values[24]["next_mm"], 25)
                        self.assertEqual(values[43]["previous_mm"], 42)
                        self.assertNotIn("next_mm", values[12])
                        self.assertNotIn("previous_mm", values[19])

    def test_classifying_simultaneous_gaps(self):
        self.batch("inmet-wis2-02.json", [(0,None,{}),(1,0,{}),(2,None,{"bad":1})])
        r = coverage.report(self.root,NOW)
        self.assertEqual(r["24"]["total"]["gaps"],
                         {"missing_field":1, "empty":0, "rejected":1, "no_report":3597})
        self.assertEqual(sum(i["missing"] for i in r["hourly"]),3599)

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
