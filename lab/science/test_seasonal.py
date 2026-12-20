"""Provas de sazonalidade local, interseções e travas prévias ao ajuste de pesos."""
from dataclasses import replace
from datetime import date, datetime, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zoneinfo import ZoneInfo

from .. import collect, sources
from . import test_science as base
from .archive import ENSEMBLES
from .models import experiment
from .report import evaluate_archive
from .seasonal import Paired, local_day, markdown, season


class CalendarTests(TestCase):
    def test_local_boundaries(self):
        rio = ZoneInfo("America/Sao_Paulo")
        manaus = ZoneInfo("America/Manaus")
        midnight = datetime(2026, 12, 1, 3, tzinfo=sources.UTC)
        self.assertEqual(season(local_day(midnight, rio, False)), ("DJF", 2027))
        self.assertEqual(season(local_day(midnight, rio, True)), ("SON", 2026))
        self.assertEqual(season(local_day(midnight, manaus, False)), ("SON", 2026))
        self.assertEqual(season(date(2028, 2, 29)), ("DJF", 2028))
        self.assertEqual(season(date(2028, 3, 1)), ("MAM", 2028))
        self.assertEqual(season(date(2028, 6, 1)), ("JJA", 2028))
        self.assertEqual(season(date(2028, 9, 1)), ("SON", 2028))

    def test_paired_archive_scores_and_competing_references(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            station = sources.stations()[0]
            panel = sources.STATIONS
            point = station["point_id"]
            rows = [dict(base.forecast(m, precipitation_mm=1 if m == "best_match" else 0,
                                       provider_probability=.93), point_id=point)
                    for m in sources.MODELS]
            for i, model in enumerate(ENSEMBLES):
                members = sources.ENSEMBLES[model.removeprefix("ensemble_")][1]
                rows.append(dict(base.forecast(model, members_mm=[1.2 if i==0 else 0]*members),
                                 point_id=point))
            collect.save(root/"forecasts-01.json", "forecasts", rows, [], [],
                         base.END - 7*base.H, panel=panel)
            obs = dict(base.observation(True, precipitation_mm=1), point_id=point)
            collect.save(root/"inmet-01.json", "inmet", [obs], [], [], base.END+3*base.H, panel=panel)
            report = evaluate_archive(root, base.CUTOFF)
            results = {r["target"]: r for r in report["seasonal"] if r["source"] == "INMET"}
            daily = results["ensemble_ge_0.2mm"]
            self.assertEqual((daily["year"],daily["season"],daily["lead"]), (2026,"DJF","6-12h"))
            self.assertEqual(daily["n"],1)
            self.assertEqual(daily["models"]["best_match"]["hits"], 1)
            self.assertEqual(daily["models"]["equal"]["hits"], 1)
            self.assertAlmostEqual(daily["models"]["equal"]["brier"], (1-1/3)**2)
            self.assertEqual(results["rain_ge_0.2mm"]["models"]["equal"]["misses"],1)
            self.assertEqual(results["rain_ge_6mm"]["models"]["best_match"]["correct_negatives"],1)
            self.assertNotIn("skill_vs_equal", daily["models"]["best_match"])
            self.assertEqual(daily["status"],"insufficient_support")
            self.assertIn("com suporte", markdown(report,"latest.json"))
            self.assertIn("seasonal-history.md", markdown(report,"latest.json"))
            self.assertNotIn("## Comparação descritiva", markdown(report,"latest.json"))
            self.assertIs(report["publish_allowed"],False)
            training = evaluate_archive(root, base.CUTOFF, train=True)
            text = markdown(training, "training.json")
            self.assertNotIn("seasonal-history.md", text)
            self.assertIn("| INMET | Chuva ≥0,2 mm | 0 | 0 | 0 | 1 | Amostra insuficiente |", text)
            self.assertIn("| INMET | Rajada ≥60 km/h |", text)

    def test_intersection_and_missing(self):
        group = Paired()
        names = ("a","b")
        day = date(2026, 12, 1)
        group.add(day, "A", 1, {"a":1,"b":None,"best_match":1}, names)
        group.add(day, "B", 0, {"a":0,"b":0}, names)
        valid = {"a":.9,"b":.1,"best_match":0}
        group.add(day,None,None,valid,names)
        group.add(day,"D",0,valid,names)
        z = group.summary()
        self.assertEqual((z["opportunities"], z["observations"], z["complete_forecasts"], z["n"]),
                         (4,3,2,1))
        self.assertEqual(z["models"]["a"]["false_alarms"],1)
        self.assertAlmostEqual(z["models"]["equal"]["absolute_calibration_gap"],.5)
        self.assertEqual(z["coverage"],.25)
        self.assertEqual(z["stations"],1)
        self.assertIn("short_season", z["blocked_by"])
        self.assertIn("concentrated", z["blocked_by"])

    def test_gate_blocks_concentrated_events_and_accepts_balanced_calendar(self):
        for balanced in (False,True):
            group = Paired()
            for i in range(90):
                day = date(2025,12,1)+timedelta(days=i)
                for j in range(4):
                    rain = int(i%3 == 0 and (balanced or j == 3))
                    group.add(day, str(j), rain, {"a":.9,"b":.1,"best_match":0}, ("a","b"))
            d = group.summary()
            self.assertEqual(d["status"], "descriptive_only" if balanced else "insufficient_support")
            self.assertEqual(d["largest_event_share"], .25 if balanced else 1)
            self.assertEqual("skill_vs_equal" in d["models"]["a"], balanced)
            if balanced:
                row = dict(d, season="DJF",year=2026,panel="stations.csv",source="INMET",
                           region="Norte", lead="0-1h",target="ensemble_ge_0.2mm")
                report = dict(seasonal=[row],since=None,as_of="2026-03-02")
                self.assertIn("## Comparação descritiva", markdown(report,"latest.json"))
                json.dumps(report,allow_nan=False)


class CalibrationControls(TestCase):
    def trial(self, rows):
        return experiment(rows, ("a","b"), base.CUTOFF)

    def test_weak_context_cannot_move_the_national_posterior(self):
        rows = list(base.TrainingTests.generated())
        # Uma estação extra, em contexto frágil e com um voto extremo em cada dia.
        extra = [replace(r, region="Sudeste",station="Isolada",horizon="12-18h",
                         x=(0,1),y=1) for r in rows if r.point == "P0"]
        before,after = self.trial(rows), self.trial(rows+extra)
        self.assertEqual(after["status"],"exploratory_only")
        self.assertEqual(before["posterior"],after["posterior"])
        self.assertEqual(before["calibration"],after["calibration"])
        self.assertIn("Sudeste/12-18h",after["windows"]["stack"]["after_context_filter"]["excluded_contexts"])
        self.assertFalse(after["regional_test_support"]["Sudeste/12-18h"]["eligible"])

    def test_recheck_after_removing_contexts(self):
        rows = [replace(r,horizon=r.point) if r.region=="Norte" else r
                for r in base.TrainingTests.generated()]
        result = self.trial(rows)
        self.assertTrue(result["windows"]["fit"]["eligible"])
        self.assertFalse(result["windows"]["fit"]["after_context_filter"]["eligible"])
        self.assertNotIn("posterior",result)

    def test_positive_concentration_cannot_hide_behind_dry_hours(self):
        rows = [replace(r,y=r.y if r.point=="P0" or r.point=="P3" and r.valid.day%10==0 else 0)
                for r in base.TrainingTests.generated()]
        trial = self.trial(rows)
        fit = trial["windows"]["fit"]
        self.assertGreater(fit["largest_event_station_share"],.8)
        self.assertLess(fit["largest_station_share"],.1)
        self.assertFalse(fit["geographical_support"])
        self.assertNotIn("posterior",trial)

    def test_gap_in_a_window(self):
        rows = [r for r in base.TrainingTests.generated()
                if not 210 <= (base.CUTOFF-r.decision).days < 240]
        trial = self.trial(rows)
        self.assertGreater(trial["windows"]["fit"]["days"],80)
        self.assertFalse(trial["windows"]["fit"]["temporal_support"])
        self.assertNotIn("posterior",trial)

    def test_optional_best_match_is_paired_not_a_vote(self):
        rows = list(base.TrainingTests.generated())
        missing = self.trial(rows)
        self.assertFalse(missing["paired_R4_vs_best_match"]["eligible"])
        complete = self.trial([replace(r,best_match=0) for r in rows])
        comparison = complete["paired_R4_vs_best_match"]
        self.assertTrue(comparison["eligible"])
        self.assertEqual(comparison["hierarchical"]["n"],comparison["best_match"]["n"])
        self.assertEqual(missing["posterior"],complete["posterior"])
        self.assertIsNotNone(complete["paired_balanced_R4_vs_R2"]["brier_skill_95"])

    def test_unsupported_holdout_fails_closed(self):
        rows = [replace(r,corridor="isolada") if r.point=="P0" else r
                for r in base.TrainingTests.generated()]
        trial=experiment(rows,("a","b"),base.CUTOFF,"isolada")
        self.assertEqual(trial["status"],"insufficient_support")
        self.assertFalse(trial["windows"]["test"]["eligible"])
