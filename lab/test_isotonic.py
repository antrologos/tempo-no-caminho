"""Calibração paralela com exemplos sintéticos, sem rede ou arquivos externos."""
from datetime import date, timedelta
import json
from math import inf, nan
from random import Random
from unittest import TestCase

from . import isotonic as iso
from . import shadow_models


def examples(groups):
    return [(p, int(i < events)) for p, n, events in groups for i in range(n)]


class IsotonicTests(TestCase):
    def test_prespecified_support_and_no_placeholder(self):
        for fit in (iso.fit, iso.fit_logistic):
            for pairs, reason in (([], "n"), ([(.2, 1)]*10+[(.4, 0)]*19, "n"),
                                  ([(.1, 0)]*26+[(.2, 1)]*4, "events"),
                                  ([(0, 0)]*4+[(1, 1)]*26, "non_events"),
                                  ([(.1, 0), (.1, 1)]*15, "distinct")):
                model = fit(iter(pairs))
                self.assertEqual(model["status"], "insufficient_support")
                self.assertIn(reason, model["blocked_by"])
                self.assertIsNone(iso.predict(model, .5))
                self.assertFalse(model["publish_allowed"])
            ready = fit(iter([(0, 0)]*25+[(1, 1)]*5))
            self.assertEqual((ready["status"], ready["n"], ready["events"]), ("ok", 30, 5))
            self.assertFalse(ready["blocked_by"])
            self.assertFalse(ready["publish_allowed"])
            self.assertIsNone(iso.predict(ready, None))

    def test_ties_weighted_cascading_merge_and_interpolation(self):
        pairs = examples([(.1, 10, 2), (.2, 10, 9), (.4, 10, 5), (.5, 20, 4), (.8, 10, 9)])
        model = iso.fit(pairs)
        self.assertEqual(len(model["blocks"]), 3)
        self.assertEqual(model["blocks"][1], dict(lo=.2, hi=.5, n=40, events=18, value=.45))
        for p, expected in ((0, .2), (.1, .2), (.15, .325), (.2, .45), (.32, .45),
                            (.5, .45), (.65, .675), (.8, .9), (1, .9)):
            self.assertAlmostEqual(iso.predict(model, p), expected)
        for fit in (iso.fit, iso.fit_logistic):
            original = fit(pairs)
            saved = json.loads(json.dumps(original, allow_nan=False))
            self.assertEqual(saved, fit(reversed(pairs)))
            self.assertEqual(iso.predict(saved, .3), iso.predict(original, .3))

    def test_inverted_order_can_only_give_a_flat_curve(self):
        pairs = [(0., True)]*20+[(1., False)]*10
        pooled = iso.fit(pairs)
        self.assertEqual(len(pooled["blocks"]), 1)
        self.assertAlmostEqual(iso.predict(pooled, .9), 2/3)
        logistic = iso.fit_logistic(pairs)
        self.assertEqual(logistic["coefficients"][1], 0)
        self.assertEqual(iso.predict(logistic, 0), iso.predict(logistic, 1))

    def test_true_extremes_and_equal_plateaus(self):
        model = iso.fit([(0., 0)]*10+[(.3, 0)]*10+[(.6, 1)]*10+[(1., 1)]*10)
        self.assertEqual(len(model["blocks"]), 2)
        self.assertEqual(iso.predict(model, 0), .005)
        self.assertEqual(iso.predict(model, 1), .995)
        self.assertAlmostEqual(iso.predict(model, .45), .5)

    def test_matches_independent_minimax_characterization(self):
        # Verificação por médias de intervalos, sem repetir o algoritmo de fusão.
        rng = Random(271)
        for _ in range(40):
            groups = [(i/10, n, rng.randint(1, n-1)) for i in range(11)
                      for n in [rng.randint(3, 30)]]
            pairs = examples(groups)
            rng.shuffle(pairs)
            model = iso.fit(pairs)

            def mean(lo, hi):
                span = groups[lo:hi+1]
                return sum(k for _, _, k in span)/sum(n for _, n, _ in span)

            for i, (p, _, _) in enumerate(groups):
                reference = max(min(mean(lo, hi) for hi in range(i, len(groups)))
                                for lo in range(i+1))
                self.assertAlmostEqual(iso.predict(model, p), reference, places=14)
            for candidate in (model, iso.fit_logistic(pairs)):
                curve = [iso.predict(candidate, i/500) for i in range(501)]
                self.assertTrue(all(0 < v < 1 for v in curve))
                self.assertEqual(curve, sorted(curve))

    def test_logistic_matches_shadow_when_each_day_has_one_pair(self):
        pairs = examples([(0., 10, 1), (.25, 10, 2), (.5, 10, 8), (1., 10, 9)])
        rows = [dict(day=(date(2026, 1, 1)+timedelta(days=i)).isoformat(), point="A",
                     region="Sul", lead="0-6h", p=p, y=y, members=None)
                for i, (p, y) in enumerate(pairs)]
        reference = shadow_models.fit(rows)
        fitted = iso.fit_logistic(pairs)
        for p in (0, .2, .45, .9, 1):
            self.assertAlmostEqual(iso.predict(fitted, p),
                                   shadow_models.predict(reference, dict(rows[0], p=p))["logistic"])

    def test_invalid_data_never_becomes_a_negative_case(self):
        ready = iso.fit([(0, 0), (1, 1)]*20)
        for p in ("0.1", nan, inf, -inf, -1, 1.01, True):
            with self.subTest(p=p), self.assertRaises(ValueError):
                iso.predict(ready, p)
        for bad in ((nan, 0), (None, 0), (False, 1), (.5, None), (.5, nan), (.5, -1),
                    (.3, "1"), (.3, .1), (.1, 0, 1), (.2,), None):
            for fit in (iso.fit, iso.fit_logistic):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    fit([bad])
