"""Conjuntos, versões e relógio da comparação exploratória de chuva."""
from unittest import TestCase

from . import simplicity as sim, test_extremes as fixtures

H, END = fixtures.H, fixtures.END


def record(ahead, p, *, point=None, engine="a"):
    t = END-ahead*H
    return t, t+H/6, engine, {"rain": (p, [.2, .4, .6]), "point": (point, [.2, .4, .6])}


class ComparisonTests(TestCase):
    def test_equal_ablations_keep_same_cases(self):
        a, b, c = sim.ENSEMBLES
        result = sim.variants(.22, [.1, .3, .5])
        self.assertEqual([result["app"], result["dry"], result[a]], [.22, 0, .1])
        self.assertAlmostEqual(result["equal"], .3)
        for key, expected in zip((a, b, c), (.4, .3, .2)):
            self.assertAlmostEqual(result["without_"+key], expected)
        for members in (None, [None, .3, .5], [.3, .5]):
            self.assertFalse(sim.variants(.22, members))
        self.assertFalse(sim.variants(None, [.1, .3, .5]))

    def test_transitions_and_different_rain_definitions(self):
        series = {(str(i), END, mm): [record(7, p, point=p), record(3, q, point=q, engine="b")]
                  for i, (mm, p, q) in enumerate(((.2, 0, .3), (0, .3, 0), (.15, 0, .3), (6, .3, 0)))}
        report = sim.compare(series, "rain")
        self.assertEqual({s["n"] for s in report["ablation"].values()}, {4})
        self.assertEqual(report["ablation"]["dry"]["misses"], 2)
        updates = report["updates"]
        self.assertEqual(updates["changes"], dict(lost=1, recovered=1, false_removed=1, false_added=1))
        self.assertEqual(updates["engine_changes"], 4)
        self.assertEqual(updates["min_gap_h"], 4)
        self.assertEqual(sim.compare(series, "point")["updates"]["events"], 3)
        self.assertEqual(sim.compare(series, "point", common=True)["events"], 2)

    def test_missing_last_round_never_falls_back(self):
        series = {("X", END, 0): [record(8, 0, point=.3), record(6, .8, point=.2), record(2, .2)]}
        self.assertEqual(sim.compare(series, "point")["ablation"]["app"]["n"], 0)
        self.assertEqual(sim.compare(series, "rain")["updates"]["n"], 1)
        for key in ("rain", "point"):
            self.assertEqual(sim.compare(series, key, common=True)["n"], 0)


class ArchiveTests(TestCase):
    def setUp(self):
        self.fx = fixtures.ExtremeTests()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)

    def report(self, at=END+H):
        return sim.evaluate(self.fx.data, clock=lambda: at)

    def test_earliest_latest_and_partial_forecast(self):
        self.fx.snapshot(.3, ahead=6)
        self.fx.snapshot(0, ahead=3, partial=True)
        self.fx.snapshot(.8, ahead=2, delay=H/2+H/3600)
        self.fx.observe(6)
        self.assertEqual(self.report(END+H/3)["measured"], 0)
        report = self.report()
        self.assertFalse(report["publish_allowed"])
        self.assertEqual(report["measured"], 1)
        self.assertEqual(report["tasks"]["heavy"]["updates"]["changes"]["lost"], 1)
        self.assertEqual(report["tasks"]["heavy"]["ablation"]["app"]["n"], 0)
        self.assertEqual(report["common_updates"]["rain"]["n"], 0)
        self.assertNotIn("None", sim.markdown(report))

    def test_same_engine_and_recent_use_distinct_earlier_rounds(self):
        build = self.fx.sample
        def sample(decision, model, values):
            if model == "best_match":
                values = dict(values, provider_probability=.4 if decision == END-8*H else 0)
            return build(decision, model, values)
        self.fx.sample = sample
        for ahead in (8, 5, 3):
            self.fx.snapshot(.5, ahead=ahead)
        self.fx.observe(.15)
        report = self.report()
        before = report["same_engine"]["point"]
        self.assertEqual(before["n"], 1)
        self.assertEqual(before["changes"]["false_removed"], 1)
        self.assertEqual(before["within_3h"], 0)
        self.assertEqual(report["tasks"]["point"]["updates"]["changes"]["lost"], 1)
        recent = report["recent_updates"]["point"]
        self.assertEqual(recent["within_3h"], 1)
        self.assertEqual(recent["changes"]["false_removed"], 0)

    def test_reject_corrupted_reference(self):
        self.fx.snapshot(.3, corrupt_ref=True)
        with self.assertRaisesRegex(ValueError, "referências"):
            self.report()

    def test_exploration_never_reaches_confirmation(self):
        report = self.report(sim.shadow.LOCK+72*H)
        self.assertEqual(report["as_of"], report["lock"])
        self.assertEqual(sim.utc(report["as_of"])-sim.utc(report["since"]), 720*H)
        self.assertEqual(report["common_updates"]["rain"]["n"], 0)
