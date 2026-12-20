"""Ensaios sintéticos dos candidatos paralelos. Não consultam a rede."""
from datetime import date, timedelta
import json
from math import exp, isfinite
from random import Random
from unittest import TestCase

from . import shadow_models as sm


def sample(i=0, **changes):
    row = dict(day=(date(2026, 1, 1)+timedelta(days=i)).isoformat(), point="IN10000",
               region="Norte", lead="0-6h", p=.2, y=1, members=[0., .5, 1.])
    row.update(changes)
    return row


class ShadowModelsTests(TestCase):
    def test_empty_and_limited_models_are_never_publishable(self):
        blank = sm.fit([])
        self.assertEqual(blank["metadata"]["status"], "empty")
        self.assertFalse(blank["publish_allowed"])
        self.assertEqual(sm.predict(blank, sample()), {})
        self.assertEqual(sm.uncertainty(blank, sample()), {})
        few = sm.fit([sample(y=0)])
        self.assertEqual(few["metadata"]["status"], "limited")
        self.assertFalse(few["publish_allowed"])
        self.assertEqual(few["metadata"]["event_days"], 0)
        self.assertEqual(few["metadata"]["non_event_days"], 1)
        self.assertEqual(sm.fit([sample(i) for i in range(50)])["metadata"]["status"], "limited")

    def test_ends_and_separation_remain_finite(self):
        for p in (0, 1):
            for y in (0, 1):
                rows = [sample(i, p=p, y=y, members=[p]*3) for i in range(100)]
                fitted = sm.fit(rows)
                json.dumps(fitted, allow_nan=False)
                for level in (0, .01, .5, .99, 1):
                    estimates = sm.predict(fitted, sample(p=level, members=[p]*3))
                    self.assertEqual(set(estimates), {"bayes", "logistic", "stack", "base_rate"})
                    self.assertEqual(estimates["stack"], p)
                    for name in ("base_rate", "bayes", "logistic"):
                        self.assertTrue(isfinite(estimates[name]) and 0 < estimates[name] < 1)
                lo = sm.predict(fitted, sample(p=0))
                hi = sm.predict(fitted, sample(p=1))
                self.assertLessEqual(lo["logistic"], hi["logistic"])
        one = sm.predict(sm.fit([sample(p=0)]), sample(p=0))
        self.assertLess(one["logistic"], .1)

    def test_single_leaf_exact_posterior_counts_one_likelihood(self):
        # A distribuição inicial do filho é estacionária. Com uma única folha
        # observada, sua marginal é a priori vezes a verossimilhança, uma vez.
        row = sample(p=.5)
        fitted = sm.fit([row])
        q = [1/(1+exp(-d)) for d in sm.SHIFTS]
        evidence = sum(v*w for v, w in zip(q, sm.PRIOR))
        posterior = [v*w/evidence for v, w in zip(q, sm.PRIOR)]
        mu = sum(v*w for v, w in zip(q, posterior))
        sd = sum(w*(v-mu)**2 for v, w in zip(q, posterior))**.5
        summary = sm.uncertainty(fitted, row)
        self.assertAlmostEqual(summary["mean"], mu, places=13)
        self.assertAlmostEqual(summary["sd"], sd, places=13)
        self.assertLess(summary["q05"], summary["q95"])
        self.assertEqual(summary["mean"], sm.predict(fitted, row)["bayes"])

    def test_day_region_cap_and_balance_among_leads_and_stations(self):
        a, b = sample(), sample(point="B", y=0, members=[.9, .1, .2])
        c = sample(lead="6-18h", point="C", members=[.6, .2, .3])
        base = sm.fit([a, b, c])
        repeated = sm.fit([a]*100+[b, c])
        self.assertEqual(repeated["metadata"]["region_days"], 1)
        # Metade da massa para cada horizonte, a primeira metade entre A e B.
        self.assertAlmostEqual(repeated["base_rate"], (.5+.25+.5)/2)
        first, many = sm.predict(base, a), sm.predict(repeated, a)
        for key in first:
            self.assertAlmostEqual(first[key], many[key], places=12)
        other = sm.fit([a, b, c, sample(region="Sul", point="D", y=0)])
        self.assertEqual(other["metadata"]["region_days"], 2)
        self.assertAlmostEqual(other["base_rate"], (.5+.25+.5)/3)

    def test_partial_pooling_and_reuse_of_unseen_context(self):
        fitted = sm.fit([sample(i) for i in range(40)])
        local = sm.predict(fitted, sample())
        lead = sm.predict(fitted, sample(lead="18-48h"))
        region = sm.predict(fitted, sample(region="Nordeste"))
        self.assertGreater(local["bayes"], lead["bayes"])
        self.assertGreater(lead["bayes"], region["bayes"])
        self.assertGreater(region["bayes"], .2)
        self.assertGreater(local["stack"], region["stack"])
        self.assertGreater(region["stack"], .5)
        for branch in (fitted["stack"]["national"], *fitted["stack"]["contexts"].values()):
            self.assertAlmostEqual(sum(branch["mean"]), 1)
            self.assertTrue(all(v >= 0 for v in branch["sd"]))
        self.assertEqual(sm.predict(fitted, sample(point="O")), local)

    def test_incomplete_ensembles_are_not_imputed(self):
        complete = sm.fit([sample()])
        for missing in (None, [], [0., 1.], [1, None, 0], [0, .5, float("nan")], [0, 1, 2]):
            x = sample(members=missing)
            subset = sm.fit([x])
            self.assertEqual(subset["metadata"]["stack"]["status"], "empty")
            self.assertNotIn("stack", sm.predict(complete, x))
            self.assertNotIn("stack", sm.predict(subset, sample()))
            self.assertEqual(sm.predict(complete, x), sm.predict(subset, x))
        mixed = sm.fit([sample(), sample(1, members=None, y=0)])
        self.assertEqual(mixed["metadata"]["stack"]["rows"], 1)
        self.assertEqual(mixed["metadata"]["rows"], 2)
        self.assertEqual(mixed["stack"], complete["stack"])

    def test_format_order_and_labels_do_not_leak(self):
        rows = [sample(i, p=i%7/6, y=i%2, members=None if i%2 else [0, .5, 1],
                       lead=sm.LEADS[i%4], region=("Sul", "Norte", "Nordeste")[i%3])
                for i in range(60)]
        fitted = sm.fit(rows)
        self.assertEqual(fitted["metadata"]["status"], "experimental")
        self.assertEqual(fitted["metadata"]["stack"]["status"], "limited")
        restored = json.loads(json.dumps(fitted, allow_nan=False))
        Random(1).shuffle(rows)
        self.assertEqual(json.dumps(fitted), json.dumps(sm.fit(rows)))
        self.assertEqual(fitted, restored)
        x = sample(lead="48-72h")
        x.pop("y")
        before = sm.predict(restored, x)
        self.assertEqual(sm.predict(fitted, dict(x, day="2030-01-01", y=1)), before)
        self.assertEqual(sm.predict(fitted, dict(x, y=0)), before)
        self.assertEqual(fitted, restored)

    def test_invalid_inputs_are_not_silently_negative_cases(self):
        for change in ({"y": 3}, {"y": None}, {"p": float("nan")}, {"p": True}, {"p": -1},
                       {"p": 1.1}, {"lead": "0-24h"}, {"day": "2026-02-30"},
                       {"point": ""}, {"region": ""}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                sm.fit([sample(**change)])
