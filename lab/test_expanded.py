"""Painel complementar de 60 pluviômetros, com respostas locais e relógio fixo."""
from contextlib import ExitStack, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import call, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from . import cemaden, collect as c, sources as s
from .science.report import evaluate_archive
from .test_cemaden import NOW, sample

H = c.HOUR
ISSUED = NOW - 4*H


class Expanded(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.sites = {p["point_id"]: p for p in cemaden.extra_points()}
        self.day = self.root / ISSUED.strftime("%Y/%m/%d")

    def usage(self, stamp, cost):
        path = self.root / stamp.strftime("%Y/%m/%d/quota.json")
        c.atomic(path, c.encode([{"cost": cost, "time": stamp.timestamp()}]))

    def test_extra_due_requires_whole_reserve_across_midnight(self):
        self.assertTrue(c.extra_due(self.root, ISSUED))
        # Seis consultas de dez pontos por família, incluindo o histórico.
        reserve = 6*(c.COST["forecast"] + c.COST["history"])
        self.assertEqual(reserve, 330)
        for age, limit in ((H/2, 4700), (23*H, c.BUDGET)):
            with self.subTest(age=age):
                self.usage(ISSUED-age, limit-reserve)
                self.assertTrue(c.extra_due(self.root, ISSUED))
                self.usage(ISSUED-age, limit-reserve+1)
                self.assertFalse(c.extra_due(self.root, ISSUED))
                self.usage(ISSUED-age, 0)
        self.usage(ISSUED-24*H, c.BUDGET)
        self.assertTrue(c.extra_due(self.root, ISSUED))

    def test_only_one_extra_issue_per_rolling_day(self):
        row = dict(point_id=next(iter(self.sites)), model=s.MODELS[0],
                   quality="ok", retrieved_at=s.iso(ISSUED))
        c.save(self.day / "forecasts-extra-18.json", "forecasts", [row], [], [],
               ISSUED, panel=s.EXTRA)
        self.assertFalse(c.extra_due(self.root, ISSUED+23*H))
        self.assertTrue(c.extra_due(self.root, ISSUED+24*H))

    def run_expanded_cli(self, *, limited=False, available=False):
        # Aplicar a CLI real e a fila de coleta. Isolar os serviços externos.
        ok = dict(records=1, points=1, quality={"ok": 1}, errors=[])
        original = c.collect
        requests = []

        def refused(url):
            requests.append(url)
            raise HTTPError(url, 429, "cota", {}, None)

        def collect(root, name, hours, **kwargs):
            if name == "observations":
                return ok
            fetch = self.weather if available else refused
            return original(root, name, hours, fetch=fetch, clock=lambda: ISSUED, **kwargs)

        argv = ["collect", "network", "--data", str(self.root), "--skip-core", "--expanded"]
        with ExitStack() as stack:
            stack.enter_context(redirect_stdout(StringIO()))
            stack.enter_context(patch("sys.argv", argv))
            stack.enter_context(patch.object(s, "now", return_value=ISSUED))
            collect_mock = stack.enter_context(patch.object(c, "collect", side_effect=collect))
            gauges = stack.enter_context(patch.object(cemaden, "capture", return_value=ok))
            sources = [stack.enter_context(patch(f"lab.{m}.capture", return_value=ok))
                       for m in ("inmet_live", "ghcnh_fill", "ghcnh")]
            if limited:
                with self.assertRaisesRegex(SystemExit, "previsões complementares"):
                    c.main()
            else:
                c.main()
        self.assertEqual(gauges.call_args_list, [call(self.root), call(self.root, extra=True)])
        for observed in sources:
            observed.assert_called_once()
        collect_mock.assert_any_call(self.root, "observations", 8, compact=True)
        self.assertEqual(collect_mock.call_count, 1 + int(limited) + 2*int(available))
        self.assertEqual(len(requests), int(limited))
        if available:
            collect_mock.assert_any_call(self.root, "forecasts", 72, panel=s.EXTRA)
            collect_mock.assert_any_call(self.root, "hindcasts", 24, panel=s.EXTRA)

    def test_without_quota_still_collects_all_observations(self):
        self.usage(ISSUED-H, c.BUDGET)
        path = self.day / "quota.json"
        before = path.read_bytes()
        self.run_expanded_cli()
        self.assertEqual(path.read_bytes(), before)

    def test_429_blocks_remaining_batches_and_history(self):
        self.run_expanded_cli(limited=True)
        info = c.verify(next(self.root.rglob("forecasts-extra-*.json")))
        self.assertEqual(info["errors"][0]["reason"], "HTTP 429")
        self.assertEqual(info["records"], 0)
        self.assertFalse(list(self.root.rglob("hindcasts-*.json")))
        self.assertFalse(c.extra_due(self.root, ISSUED+H))

    def weather(self, url):
        query = parse_qs(urlsplit(url).query)
        models = query["models"][0].split(",")
        history = "past_hours" in query
        if history:
            self.assertEqual(models, [s.WN3])
            self.assertEqual(query["forecast_hours"], ["0"])
            self.assertEqual(query["past_hours"], ["24"])
            offsets = range(-24, 0)
            units = {key: unit for key, (_, unit) in s.SUMMARY.items()}
        else:
            self.assertEqual(models, list(s.MODELS))
            self.assertEqual(query["forecast_hours"], ["73"])
            offsets = range(73)
            units = {f"{key}_{model}": unit for model in models for key, (_, unit) in s.VARS.items()}
        hourly = {key: [1.0]*len(offsets) for key in units}
        hourly["time"] = [(ISSUED+i*H).strftime("%Y-%m-%dT%H:%M") for i in offsets]
        result = [dict(latitude=float(lat), longitude=float(lon), utc_offset_seconds=0,
                       hourly=hourly, hourly_units=units)
                  for lat, lon in zip(query["latitude"][0].split(","), query["longitude"][0].split(","))]
        self.assertEqual(len(result), 10)
        return result, "sha", ISSUED

    def gauge(self, url):
        return sample(self.sites["CM" + url.split("/")[-2]]), "sha", NOW

    def test_complete_72h_and_wn3_are_evaluated_separately(self):
        self.run_expanded_cli(available=True)
        future = c.verify(next(self.day.glob("forecasts-extra-*.json")))
        past = c.verify(next(self.day.glob("hindcasts-extra-*.json")))
        for info in (future, past):
            self.assertEqual(info["errors"], [])
            self.assertEqual(info["points"], 60)
            self.assertEqual(len(info["requests"]), 6)
            self.assertEqual(info["panel_file"], "extra.csv")
        self.assertEqual(future["models"], {model: 60*72 for model in s.MODELS})
        self.assertEqual(past["models"], {s.WN3: 60*24})
        self.assertEqual(sum(x["cost"] for x in json.loads((self.day / "quota.json").read_bytes())), 330)
        observations = cemaden.capture(self.root, self.gauge, lambda: NOW, extra=True)
        self.assertEqual(observations["records"], 60*94)
        self.assertFalse(observations["errors"])
        report = evaluate_archive(self.root, NOW + H/2)
        self.assertEqual(report["counts"]["missing_model_slots"], 0)
        self.assertEqual(set(report["inventory"]), set(s.MODELS))
        self.assertTrue(all(x["source"] == "CEMADEN" and x["panel"] == "extra.csv"
                            and x["provisional"] for x in report["scores"]))
        self.assertFalse(any(x["target"].startswith("ensemble") for x in report["scores"]))
        # Já se passaram quatro horas. Os sensores ainda têm duas horas de margem.
        rain = [x for x in report["scores"] if x["target"] == "rain_mm" and x["model"] == s.MODELS[0]]
        self.assertEqual(sum(x["opportunities"] for x in rain), 4*60)
        self.assertEqual(sum(x["n"] for x in rain), 2*60)
        retrospective = report["retrospective_only"]
        self.assertEqual(sum(x["n"] for x in retrospective if x["quantile"] == .5), 24*60)

    def test_late_gauge_revision_is_saved_and_not_counted_twice(self):
        point = next(iter(self.sites.values()))
        with patch.object(cemaden, "extra_points", return_value=[point]):
            first = cemaden.capture(self.root, self.gauge, lambda: NOW, extra=True)
            self.assertEqual(first["records"], 94)
            later = NOW+H

            def revised(url):
                source, sha, _ = self.gauge(url)
                source["acumulados"][1][1] = 3.1
                return source, sha, later

            second = cemaden.capture(self.root, revised, lambda: later, extra=True)
            self.assertEqual(second["records"], 25)
            rows = list(c.read(self.root / later.strftime("%Y/%m/%d/cemaden-extra-%H.jsonl.gz")))
            self.assertEqual(rows[0]["values"]["precipitation_mm"], 3.1)
            self.assertEqual(rows[0]["retrieved_at"], s.iso(later))
            report = evaluate_archive(self.root, later+H)
            self.assertEqual(report["site_hours_by_source"]["CEMADEN"], 95)
