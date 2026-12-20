"""Viagens sintéticas. Nenhuma rede, credencial ou edição do acervo."""
from collections import Counter
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import journey_skill as j, journey_skill_stats as stats, test_route_eval as fixtures
from .journey_skill_markdown import markdown

H = j.HOUR
START = stats.START
CUTS = dict(path=.30, equal=.30, gfs=.33, wn3=.45, combined=.46)


def trip(mm=(0, .2), path=(.3, 0), forecast=(.1, .3), at=START):
    values = dict.fromkeys(stats.CANDIDATES, forecast)
    return stats.Journey(at, "rota", "Norte", "original", "regular", mm, dict(values, path=path))


class MatchedTrips(TestCase):
    def test_thresholds_and_wrong_location(self):
        r = stats.compare([trip()], "rain", CUTS)
        self.assertEqual(r["path"]["hits_without_shared_stop"], 1)
        self.assertEqual(r["paired"]["equal"]["candidate"]["hits_without_shared_stop"], 0)
        self.assertEqual(r["paired"]["gfs"]["candidate"]["misses"], 1)
        self.assertAlmostEqual(r["path"]["stop_brier"], (.3**2 + 1)/2)
        self.assertEqual(r["all_common"]["combined"]["n"], 1)

    def test_no_summed_probabilities_and_no_double_counting(self):
        rows = [trip((6, 8), (.29, .29), (.3, .3)), trip((0, 0), (0, 0), (0, 0)),
                trip((.2, 0), (.3, .3), (0, 0))]
        score = stats.compare(rows, "heavy", dict.fromkeys(CUTS, .30))
        path = score["path"]
        self.assertEqual((path["events"], path["misses"], path["false_alarms"]), (1, 1, 1))
        self.assertEqual(path["risk_without_alert"], .5)
        self.assertEqual(score["paired"]["wn3"]["delta"], dict(false_alarms=-1, misses=-1))

    def test_complete_intersections_are_specific_to_each_contrast(self):
        a = trip()
        a.forecasts["gfs"] = (None, 0)
        b = trip((0, 0), (0, 0))
        b.forecasts["wn3"] = (0, 1.2)
        data = [a, b, trip(mm=(0, None)), trip(path=(0, None)), trip(mm=(0, 700))]
        r = stats.compare(data, "rain", CUTS)
        self.assertEqual((r["scheduled"], r["observed"], r["path"]["n"]), (5, 3, 2))
        self.assertEqual(r["paired"]["gfs"]["reference"]["events"], 0)
        self.assertEqual(r["paired"]["wn3"]["reference"]["events"], 1)
        self.assertEqual(r["paired"]["equal"]["n"], 2)
        self.assertEqual(r["all_common"]["path"]["n"], 0)
        self.assertIsNone(r["all_common"]["path"]["risk_without_alert"])

    def test_paired_blocks_keep_dates_and_routes_together(self):
        def sample(n):
            rows = []
            for i in range(n):
                at = START + i*stats.BLOCK
                rows.extend([trip((1, 0), (0, 0), (.3, 0), at), trip((0, 0), (.3, 0), (0, 0), at)])
            r = stats.compare(rows, "rain", CUTS, intervals=True)
            return r["paired"]["equal"]["uncertainty"]
        sparse = sample(5)
        self.assertIsNone(sparse["misses_per_1000"])
        self.assertEqual(sparse["blocks"], 5)
        enough = sample(6)
        self.assertEqual(enough, sample(6))
        self.assertEqual(enough["false_per_1000"], [-500., -500.])
        self.assertEqual(enough["misses_per_1000"], [-500., -500.])

    def test_no_interval_for_rare_events_in_a_single_block(self):
        r = stats._uncertainty({i: [20, int(i == 0), 1, 0] for i in range(8)})
        self.assertIsNone(r["misses_per_1000"])
        self.assertEqual(r["false_per_1000"], [50., 50.])

    def test_no_event_no_candidates(self):
        r = stats.compare([], "heavy", CUTS)
        self.assertIsNone(r["path"]["stop_brier"])
        self.assertIsNone(r["paired"]["combined"]["coverage"])
        self.assertIsNone(r["paired"]["wn3"]["delta_per_1000"]["misses"])


class Chronology(TestCase):
    def test_receipt_after_departure_cannot_replace_earlier_one_on_later_stop(self):
        point, offset = next((p, t) for p, t in j.OFFSETS.items() if t == 3)
        block = ("a", 0)
        departure = START+3*H
        end = departure+4*H
        issues = [{(block, end): (departure-H, "first")}, {(block, end): (departure, "later")}]
        with patch.object(j.receipts, "_select", side_effect=issues):
            result = j._select_issues(issues, {}, {block: (point,)}, end+H)
        self.assertEqual(result[point, end], (departure-H, "first", block))

    def test_pilot_forecast_never_enters_forward_panel(self):
        block = ("a", 0)
        point = next(p for p, t in j.OFFSETS.items() if t == 0)
        end = START+H
        with patch.object(j.receipts, "_select", return_value={(block, end): (START-H, "pilot")}):
            self.assertEqual(j._select_issues([1], {}, {block: (point,)}, end+H), {})

    def test_contemporary_window_and_freeze_before_departure(self):
        d = START+4*H
        snapshot = j.routes.Snapshot(START, START+H/4, ("v", "engine"), {})
        key = "station", d+H
        features = {("INMET", START): {key: dict(rain=.1, window=(.5, 7))}}
        models = {k: j.wn_shadow.frozen(k) for k in ("wn3", "mean", "gfs")}
        def forecast(issued):
            return j._prediction(snapshot, key, "INMET", d, "rain", features,
                                 {key: (issued, "signature", "panel")},
                                 {key: ((0, .1, .2, 1, 12), 6)}, models, Counter())
        self.assertAlmostEqual(forecast(START+H/2)["combined"], .936248955105286)
        self.assertIsNone(forecast(START+H/2+timedelta(seconds=1))["wn3"])
        snapshot.generated = d
        with self.assertRaisesRegex(ValueError, "antes da partida"):
            forecast(START)

    def test_verified_station_cannot_authorize_another_departure(self):
        end = START+8*H
        block = ("panel", 0)
        selected = {("a", end): (START+H, "match", block), ("b", end): (START+2*H, "different", block)}
        first = {(block, end): (("rank",), "match", None)}
        values = {("a", end): 1, ("b", end): 2}
        with patch.object(j.receipts, "_issues", return_value=[]), patch.object(j, "_select_issues", return_value=selected), \
             patch.object(j.receipts, "_first", return_value=(first, {})), patch.object(j.wn_skill, "_confirmed", return_value=values):
            _, accepted = j._verified(None, {"hindcasts": []}, {}, {}, {}, {}, end+2*H)
        self.assertEqual(accepted, {("a", end): 1})


class ArchiveTests(TestCase):
    def setUp(self):
        self.fx = fixtures.RouteTests()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.d = START+4*H

    def test_last_stop_must_have_ended_strictly_before_cut(self):
        self.fx.snapshot(self.d-2*H, H/6, departure=self.d)
        self.fx.observe(departure=self.d)
        before = j.report(self.fx.data, self.d+5*H)
        after = j.report(self.fx.data, self.d+5*H+H/20)
        self.assertFalse(after["publish_allowed"])
        self.assertEqual(before["forward"]["rain"]["total"]["path"]["n"], 0)
        score = after["forward"]["rain"]["total"]
        self.assertEqual(score["path"]["n"], 1)
        self.assertEqual(score["paired"]["gfs"]["n"], 0)
        self.assertEqual(markdown(after), markdown(json.loads(j.encode(after))))
        self.assertEqual(len(after["pilot"]["rain"]["by_route"]), 24)

    def test_late_snapshot_and_corruption(self):
        meta = self.fx.snapshot(self.d-H/6, H/6, departure=self.d)
        self.fx.observe(departure=self.d)
        cut = self.d+6*H
        result = j.report(self.fx.data, cut)
        self.assertEqual(result["forward"]["rain"]["total"]["path"]["n"], 0)
        meta.with_suffix(".jsonl.gz").write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "inconsistente"):
            j.report(self.fx.data, cut)

    def test_pilot_replay_has_separate_outcomes_and_bindings(self):
        departure = j.FIRST+3*H
        self.fx.snapshot(departure-2*H, H/6, departure=departure)
        self.fx.observe(departure=departure)
        def current(inputs, _):
            return [[dict(end=x["end"], pop=0, p6=0) for x in point] for point in inputs]
        with patch.object(j.op, "run_js", side_effect=current):
            r = j.report(self.fx.data, departure+6*H)
        self.assertEqual(r["pilot"]["rain"]["total"]["path"]["hits"], 1)
        self.assertEqual(r["current_replay"]["rain"]["total"]["path"]["misses"], 1)
        self.assertEqual(r["forward"]["rain"]["total"]["path"]["n"], 0)
        self.assertTrue("Reexecução do piloto" in markdown(r))

    def test_aware_clock_and_lock(self):
        with self.assertRaises(ValueError):
            j.report(self.fx.data, START.replace(tzinfo=None))


class DecisionValueTests(TestCase):
    def test_protection_break_even(self):
        from .journey_skill_markdown import value
        self.assertEqual(value(dict(n=4,hits=0,false_alarms=0,misses=2)),[])
        self.assertEqual(value(dict(n=4,hits=3,false_alarms=1,misses=0)),[])
        self.assertIn("nenhuma relação",value(dict(n=10,hits=2,false_alarms=3,misses=2))[0])
        actual=value(dict(n=317,hits=24,false_alarms=88,misses=12))[0]
        self.assertIn("21,4%",actual)
        self.assertIn("5,9%",actual)
