import json
from unittest import TestCase

import numpy as np

from . import decision, regional, study, wn_series
from .. import wn_shadow


class RegionalTest(TestCase):
    def test_release_restrictions(self):
        plan = list(wn_series.saturday_calendar())
        regional.validate_schedule(plan, wn_series.calendar())
        for other in (plan[:-1], plan[:-1]+[plan[0]]):
            with self.assertRaises(ValueError):
                regional.validate_schedule(other, [])
        with self.assertRaises(ValueError):
            regional.validate_schedule(plan, [plan[0]])

    def test_forward_matches_historical_in_every_region(self):
        lock = json.loads(regional.LOCK.read_text())
        for k in regional.CANDIDATES:
            for label, region in wn_shadow.REGIONS.items():
                values = np.arange(0, 30, .25)
                p = dict(wn3=values, q90=2*values, rain=values+.1, near=2*values+.5,
                         region=np.full(len(values), study.REGIONS.index(region)))
                pred = regional.predict(p, k, lock[k])
                agg = wn_shadow.regional_model(lock, k, label)
                data = zip(*(p[f] for f in decision.FEATURES[k]))
                rows = [wn_shadow.predict(agg, *map(float, row)) for row in data]
                np.testing.assert_allclose(rows, np.stack([pred["rain"], pred["heavy"]], axis=1),
                                           atol=1e-12, rtol=0)

    def test_missing_context_excludes_only_the_combination(self):
        row = dict(region="Sul", mean=.7, p90=2, mm=.3, rain=.4, combo=None)
        other = dict(row, region="Norte", mm=0., combo=dict(rain=.5), window=(.4, .8))
        result = wn_shadow.regional_report([row, other])
        self.assertEqual(result["all"]["wn3"]["n"], 2)
        self.assertEqual(result["all"]["mean"]["n"], 1)
        self.assertIsNone(result["by_region"]["Sul"]["mean"]["delta_brier"])
        self.assertEqual(result["by_region"]["Norte"]["mean"]["n"], 1)

    def test_integrity(self):
        lock = json.loads(regional.LOCK.read_text())
        self.assertEqual(lock["national_sha256"], decision.digest(decision.LOCK))
        self.assertEqual(lock["protocol_sha256"], decision.digest(regional.LOCK.with_name("PROTOCOLO-06Z.md")))
        result = json.loads(regional.LOCK.with_name("prova-06z.json").read_text())
        self.assertEqual(result["lock_sha256"], decision.digest(regional.LOCK))
        self.assertEqual(result["both"], decision.both_improve(result["primary"]["delta"]))
        for key, row in result["scores"].items():
            for field in ("n", "wet", "false", "hits", "misses", "correct_dry"):
                self.assertEqual(sum(result["groups"][k][key]["rain"][field] for k in study.REGIONS),
                                 row["rain"][field])

    def test_invalid_region(self):
        with self.assertRaises(ValueError):
            regional.design(dict(region=np.array([-1])), 'wn3')
