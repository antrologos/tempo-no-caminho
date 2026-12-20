import copy
import json
from unittest import TestCase

import numpy as np

from . import decision as d, diagnostics, extension, study, wn_series


class Tests(TestCase):
    def test_closed_calendar(self):
        dates = list(wn_series.fresh_calendar())
        self.assertEqual(len(dates), 44)
        self.assertEqual(len(set(t for t, _ in dates)), 22)
        self.assertTrue(all(str(t).endswith("T12") for t, _ in dates))
        prior = {int(t.astype(int))+h for t, h in wn_series.calendar()}
        self.assertFalse(prior.intersection(int(t.astype(int))+h for t, h in dates))

    def test_irregular_input(self):
        for value in (-1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                d.matrix({"rain": [value]}, ("rain",))
        with self.assertRaises(ValueError):
            d.logistic(np.ones((10, 2)), np.zeros(10, bool))

    def test_intercept(self):
        b = d.logistic(np.column_stack([np.ones(4), np.zeros(4)]), np.array([1, 0, 0, 0]))
        np.testing.assert_allclose(b, [np.log(1/3), 0], atol=1.e-9)

    def test_cutoff_checks_both_errors(self):
        risk = np.array([.8, .1, .5, .7])
        y = np.array([True, False, True, False])
        self.assertEqual(d.choose(y, risk, dict(false=1, misses=2)), .8)
        self.assertEqual(d.choose(y, risk, dict(false=2, misses=1)), .5)
        with self.assertRaises(ValueError):
            d.choose(y, risk, dict(false=0, misses=2))

    def test_exclusions(self):
        a = dict(end=np.array([study.FIT_END-10]), held=np.array([False]))
        b = dict(init=np.array([study.TEST_START]), end=np.array([extension.JULY]), held=a["held"])
        with self.assertRaises(ValueError):
            d.freeze(a, b)
        with self.assertRaises(ValueError):
            d.freeze(a, dict(b, end=b["end"]-1, held=~b["held"]))

    def test_proof_is_strict(self):
        self.assertFalse(d.both_improve(dict(ci=None)))
        for high in (0, -1, 1):
            ci = dict(false_per_1000=[-9, -1], misses_per_1000=[-4, high])
            self.assertEqual(d.both_improve(dict(ci=ci)), high < 0)

    def test_neighbours_not_imputed(self):
        r = diagnostics.breakdown(np.array([0., 0., .2, 1., 6.]), np.array([1, 1, 1, 0, 0], bool),
                                  np.array([[np.nan, 2], [0, .2], [0, 0], [.3, 1], [np.nan, 0]]))
        self.assertEqual((r["false"], r["known_both"], r["rain_one_hour_away"]), (2, 1, 1))
        self.assertEqual(r["isolated"], dict(events=1, detected=1))
        self.assertEqual(r["longer"], dict(events=1, detected=0))
        self.assertEqual(r["strong"], dict(events=1, detected=0))

    def test_lock(self):
        models = json.loads(d.LOCK.read_text())
        self.assertEqual(models["protocol_sha256"], d.digest(d.LOCK.with_name("PROVA-12Z.md")))
        other = copy.deepcopy(models)
        other["mean"]["selection"]["rain"]["brier"] += 1.e-15
        self.assertTrue(d.reproduced(models, other))
        other["mean"]["rain"][0] += 1.e-14
        self.assertFalse(d.reproduced(models, other))
        x = np.arange(0, 30, .1)
        p = dict(rain=x, near=x*1.5, wn3=x*2, q90=x*4)
        for values in d.probabilities(p, models).values():
            self.assertTrue((values["rain"] <= 1.).all())
            self.assertTrue((values["heavy"] <= values["rain"]).all())
            self.assertTrue((values["heavy"] > 0.).all())

    def test_all_calibration_bins(self):
        r = d.calibration(np.array([False, True, True]), np.array([0, .01, 1]))
        self.assertEqual([g["start"] for g in r], [0., .01, .8])
        self.assertEqual(sum(g["n"] for g in r), 3)

    def test_published_totals(self):
        r = json.loads(d.LOCK.with_name("prova-12z.json").read_text())
        self.assertEqual(r["lock_sha256"], d.digest(d.LOCK))
        self.assertEqual(r["simultaneous"], d.both_improve(r["primary"]["delta"]))
        for key in ("tuned", "storm05"):
            for model in ("old_gfs", "wn3", r["winner"]):
                for field in ("n", "wet", "hits", "misses", "false", "correct_dry"):
                    total = r["scores"][model][key][field]
                    self.assertEqual(total, sum(r["groups"][k][model][key][field] for k in study.REGIONS))
