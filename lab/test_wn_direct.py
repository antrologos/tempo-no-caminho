"""Comparação prospectiva dos cinco métodos, apenas com arquivos sintéticos."""
import json
from unittest import TestCase
from unittest.mock import patch

from . import sources as s, test_wn_verified as fx, wn_shadow as shadow, wn_skill
from .science.archive import utc
from .wn_skill_markdown import _direct as render

START = utc("2026-12-21T00:00:00Z")
H = fx.H


class FiveWayTests(TestCase):
    def setUp(self):
        self.assertEqual(shadow.DIRECT_START, START)
        block = ("panel", 0)
        end = START + 4*H
        self.slot = block, end
        self.ready = {self.slot: (START, "signature")}
        self.sites = {str(i): dict(block=block) for i in range(10)}
        self.keys = [(point, end) for point in self.sites]
        self.confirmed = {key: ((0, .1, .2, 3, 12), 6) for key in self.keys}
        self.apps = {key: dict(decision=START, generated=START+H/10, rain=.3, point_rain=.3)
                     for key in self.keys}
        self.gauges = {key: .2 for key in self.keys}
        self.replay = {key: dict(window=(.5, 7)) for key in self.keys}

    def score(self):
        result = shadow._direct(self.ready, self.confirmed, self.apps, self.gauges, self.sites,
                                self.replay, shadow.frozen(), shadow.frozen("mean"))
        self.assertEqual(result["n"] + sum(result["excluded"].values()), result["opportunities"])
        self.assertTrue(all(r["n"] == result["n"] for r in result["scores"].values()))
        self.assertEqual(result["point_native"]["n"], result["n"])
        self.assertEqual(render(result), render(json.loads(json.dumps(result, sort_keys=True, allow_nan=False))))
        return result

    def test_same_cases_different_endpoints_and_frozen_probabilities(self):
        for key, mm, path, point in zip(self.keys[:4], (.1, .15, .2, 1), (0, .3, .1, .8), (.3, .3, .3, 0)):
            self.gauges[key] = mm
            self.apps[key].update(rain=path, point_rain=point)
        for key in self.keys[4:]:
            del self.gauges[key]
        result = self.score()
        self.assertEqual((result["n"], result["events"]), (4, 2))
        self.assertEqual((result["stations"], result["hours"]), (4, 1))
        metrics = result["scores"]
        self.assertEqual({k: v["cutoff"] for k, v in metrics.items()},
                         dict(path=.30, point=.30, gfs=.33, wn3=.45, combined=.46))
        for name, p in (("gfs", .5064979612874196), ("wn3", .8878682659470303),
                        ("combined", .936248955105286)):
            self.assertAlmostEqual(metrics[name]["brier"], (p*p + (1-p)**2)/2)
        for row, expected in ((metrics["point"], (1, 2, 1)), (result["point_native"], (2, 1, 1)),
                              (metrics["path"], (1, 1, 1))):
            self.assertEqual((row["hits"], row["false_alarms"], row["misses"]), expected)
        self.assertEqual(result["point_native"]["different_labels"], 1)
        self.assertAlmostEqual(result["point_native"]["brier"], (.3**2 + 2*.7**2 + 1)/4)
        self.assertAlmostEqual(metrics["point"]["brier"], (2*.3**2 + .7**2 + 1)/4)
        delta = result["comparisons"]["wn3"]["point"]
        self.assertEqual((delta["rescued"], delta["delta_misses"], delta["delta_false"]), (1, -1, 0))
        self.assertAlmostEqual(delta["delta_brier"], metrics["wn3"]["brier"]-metrics["point"]["brier"])
        self.assertIn("Ponto no critério original", "\n".join(render(result)))

    def test_missing_data_never_change_the_mask_for_one_method(self):
        k = self.keys
        del self.apps[k[0]]
        self.apps[k[1]]["decision"] = START-H
        self.apps[k[2]]["generated"] = START-H
        self.gauges[k[3]] = None
        self.apps[k[4]]["rain"] = None
        self.apps[k[5]]["point_rain"] = None
        self.replay[k[6]]["window"] = None
        del self.replay[k[7]]
        del self.confirmed[k[8]]
        result = self.score()
        self.assertEqual(result["n"], 1)
        self.assertEqual(result["excluded"], dict(no_snapshot=1, before_start=2, no_gauge=1,
                         no_path_probability=1, no_point_probability=1, no_gfs_window=2, not_confirmed=1))
        self.assertIn("janela do GFS incompleta (2)", "\n".join(render(result)))

    def test_prior_receipt_does_not_enter_even_if_hour_is_later(self):
        self.ready[self.slot] = START-H/60, "signature"
        result = self.score()
        self.assertEqual(result["opportunities"], 0)
        self.assertIsNone(result["point_native"]["brier"])
        self.assertIsNone(result["comparisons"]["combined"]["gfs"]["delta_brier"])
        self.assertIn("Ainda sem recibos", "\n".join(render(result)))

    def test_unconfirmed_block_reports_lost_coverage_and_never_imputes_rain(self):
        self.confirmed.clear()
        result = self.score()
        self.assertEqual(result["opportunities"], 10)
        self.assertEqual(result["excluded"], {"not_confirmed": 10})
        self.assertIsNone(result["scores"]["combined"]["brier"])
        self.assertIn("recibo sem confirmação (10)", "\n".join(render(result)))


class ArchiveTests(TestCase):
    def setUp(self):
        self.block = fx.ReceiptTests()
        self.block.setUp()
        self.addCleanup(self.block.doCleanups)
        self.decision = fx.END-4*H
        self.block.record(self.block.sig, received=self.decision, j=2)
        self.block.archive()
        self.block.fx.observe(.15)

    def snapshot(self, provider, *, ahead=4, wrong_coordinates=False):
        save = fx.collect.save

        def original_batch(path, name, rows, *args, **kwargs):
            best = next(r for r in rows if r["model"] == "best_match")
            best["values"]["provider_probability"] = provider
            if wrong_coordinates:
                best["latitude"] = 80
            center = next(r for r in rows if r["model"] == "gfs_seamless")
            for offset in (-2, -1, 1, 2):
                end = fx.END+offset*H
                rows.append(dict(center, valid_at=s.iso(end), interval_start=s.iso(end-H),
                                 values=dict(precipitation_mm=7 if offset == 2 else 0)))
            return save(path, name, rows, *args, **kwargs)

        with patch.object(fx.collect, "save", side_effect=original_batch):
            self.block.fx.snapshot(.2, ahead=ahead)

    def score(self):
        with patch.object(shadow, "DIRECT_START", self.decision):
            report = wn_skill.report(self.block.fx.data, fx.END+2*H)
        self.assertFalse(report["publish_allowed"])
        self.assertIn("Os cinco métodos", wn_skill.markdown(report))
        return report["verified"]["shadow"]["direct"]

    def test_point_probability_is_taken_from_contemporary_batch(self):
        self.snapshot(.3)
        self.snapshot(.9, ahead=2)
        result = self.score()
        self.assertEqual(result["n"], 1)
        self.assertEqual(result["excluded"]["no_snapshot"], 9)
        self.assertAlmostEqual(result["scores"]["point"]["brier"], .3**2)
        self.assertAlmostEqual(result["point_native"]["brier"], .7**2)
        self.assertAlmostEqual(result["scores"]["gfs"]["brier"], .5064979612874196**2)

    def test_invalid_point_probability_not_replaced_by_volume_or_later_prediction(self):
        self.snapshot(1.2)
        self.snapshot(.5, ahead=2)
        result = self.score()
        self.assertEqual(result["n"], 0)
        self.assertEqual(result["excluded"]["no_point_probability"], 1)
        self.assertIsNone(result["scores"]["path"]["brier"])

    def test_point_coordinates_must_match(self):
        self.snapshot(.4, wrong_coordinates=True)
        with self.assertRaisesRegex(ValueError, "coordenadas"):
            self.score()
