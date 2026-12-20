"""Decisões pareadas, desempate e intervalos sobre dados sintéticos."""
import hashlib
import json
import unittest

import numpy as np

from . import paired_alerts as pa
from . import study


MONDAY = int(np.datetime64("2026-01-05T00", "h").astype(np.int64))


class PairedAlertTests(unittest.TestCase):
    def test_inclusive_cutoff_and_changes_with_same_totals(self):
        y = np.array([True, False, True, False, True, False])
        base = np.array([.30, .30, .9, .8, .2, .2])
        combo = np.array([.1, .15, .5, .7, .9, .8])
        r = pa.evaluate(y, base, combo, np.full(6, MONDAY), np.full(6, 24), np.arange(6))
        self.assertEqual((r["n"], r["wet"]), (6, 3))
        for key, pred in (("base", base), ("combo", combo)):
            self.assertEqual(r[key], dict(study.score(y, pred), alerts=4))
        self.assertEqual(r["equal"], dict(r["combo"], boundary_ties=0))
        self.assertEqual(r["delta"], r["delta_equal"])
        self.assertEqual(r["delta"], dict(false=0, misses=0, rescued=1, lost=1, avoided_false=1,
                                         added_false=1, blocks=1, ci=None,
                                         brier=r["combo"]["brier"] - r["base"]["brier"]))
        json.dumps(r, allow_nan=False)

    def test_equal_counts_are_local_to_the_run_and_lead(self):
        # Os três grupos devem emitir, respectivamente, um, zero e dois avisos.
        init = np.repeat([MONDAY, MONDAY, MONDAY + 168], 2)
        lead = np.repeat([24, 48, 24], 2)
        site = np.tile([33, 110], 3)
        base = np.array([.5, .4, .4, .4, .5, .6])
        combo = np.array([.1, .2, .9, .9, 0., 0.])
        y = np.array([False, True, False, False, True, True])
        r = pa.evaluate(y, base, combo, init, lead, site, cutoff=.5)
        self.assertEqual((r["base"]["alerts"], r["combo"]["alerts"]), (3, 2))
        self.assertEqual(r["equal"], dict(n=6, wet=3, alerts=3, hits=3, false=0, misses=0,
                                         correct_dry=3, brier=r["combo"]["brier"], boundary_ties=0))
        self.assertEqual((r["delta"]["false"], r["delta"]["misses"]), (1, 2))
        self.assertEqual((r["delta_equal"]["false"], r["delta_equal"]["misses"]), (-1, -1))
        self.assertEqual(r["delta"]["brier"], r["delta_equal"]["brier"])

    def test_boundary_tie_uses_station_id_and_never_the_outcome(self):
        site = np.array([510, 0, 72, 601, 27, 41, 4])
        init = np.full(7, MONDAY)
        lead = np.array([24] * 4 + [48] * 3)
        base = np.array([.30, .30, .2, .2, .8, .8, .2])
        combo = np.array([.9, .4, .4, .4, .5, .5, .1])
        # O empate a 48 h fica todo dentro da seleção.
        winner = min(range(1, 4),
                     key=lambda i: hashlib.sha256(f"{MONDAY}/24/{site[i]}".encode()).digest())
        wet = np.zeros(7, dtype=bool)
        wet[[0, winner, 4, 5]] = True
        for y in (wet, ~wet):
            for order in (np.arange(7), np.array([2, 3, 5, 6, 0, 4, 1])):
                r = pa.evaluate(*(v[order] for v in (y, base, combo, init, lead, site)))
                self.assertEqual(r["equal"]["boundary_ties"], 1)
                self.assertEqual(r["equal"]["alerts"], 4)
                self.assertEqual(r["equal"]["hits"], 4 if y is wet else 0)

    def test_fixed_calendar_and_minimum_support(self):
        # Começar na segunda semana não pode deslocar a origem dos blocos.
        dates = MONDAY + 168 * np.arange(1, 11)
        y = np.arange(10) % 2 == 0
        cols = (y, (~y).astype(float), y.astype(float), dates, np.full(10, 24), np.zeros(10, int))
        for end, compute, blocks in ((9, True, 5), (10, False, 6), (10, True, 6)):
            r = pa.evaluate(*(v[:end] for v in cols), intervals=compute)
            for key in ("delta", "delta_equal"):
                self.assertEqual(r[key]["blocks"], blocks)
                if blocks == 5 or not compute:
                    self.assertIsNone(r[key]["ci"])
                else:
                    self.assertEqual(r[key]["ci"]["brier"], [-1., -1.])
                    self.assertEqual(r["delta_equal"]["ci"]["false_per_1000"], [0., 0.])
                    self.assertEqual(r["delta_equal"]["ci"]["misses_per_1000"], [0., 0.])

    def test_bootstrap_resamples_paired_blocks_with_unequal_sizes(self):
        # Blocos esparsos de tamanhos diferentes mudam o denominador de cada sorteio.
        size = np.arange(1, 11)
        init = np.repeat(MONDAY + 336 * np.arange(10) ** 2, size)
        n = len(init)
        site = np.arange(n)
        lead = np.full(n, 24)
        y = site % 3 == 0
        base = (site % 4) / 4
        combo = (site % 5) / 5
        result = pa.evaluate(y, base, combo, init, lead, site)
        draw = np.random.default_rng(20261220).integers(0, 10, (4000, 10))
        old, new = base >= .30, combo >= .30
        differences = [(~y & new) * 1. - (~y & old), (y & ~new) * 1. - (y & ~old),
                       (combo - y)**2 - (base - y)**2]
        for name, changes in zip(("false_per_1000", "misses_per_1000", "brier"), differences):
            by_block = np.add.reduceat(changes, np.r_[0, np.cumsum(size[:-1])])
            values = by_block[draw].sum(axis=1) / size[draw].sum(axis=1)
            if name == "brier":
                expected = np.quantile(values, [.025, .975])
            else:
                expected = np.quantile(1000 * values, [.0125, .9875])
            np.testing.assert_allclose(result["delta"]["ci"][name], expected)
        equal_ci = result["delta_equal"]["ci"]
        self.assertEqual(equal_ci["false_per_1000"], equal_ci["misses_per_1000"])
        self.assertEqual(equal_ci["brier"], result["delta"]["ci"]["brier"])
        json.dumps(result, allow_nan=False)

    def test_empty_mismatched_and_duplicate_pairs(self):
        self.assertIsNone(pa.evaluate([], [], [], [], [], []))
        args = dict(y=[True, False], base=[.2, .8], combo=[.5, .1],
                    init=[MONDAY] * 2, lead=[24, 24], site=[5, 2])
        for field, bad in (("site", [5, 5]), ("init", [MONDAY]), ("lead", [24, 0]),
                           ("base", [np.nan, .8]), ("combo", [-1., 0.]), ("y", [[True, False]]),
                           ("y", [1, 0]), ("cutoff", 1.1)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                pa.evaluate(**dict(args, **{field: bad}))
