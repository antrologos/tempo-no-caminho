"""Ensaios locais, sem acesso ao fornecedor nem simulação de alertas reais."""
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import operational as op, sources as s, test_wn_verified as fx
from . import wn_commit, wn_reference, wn_skill, wn_skill_scores as sc, wn_verified

END, H = fx.END, fx.H


class ScoreTests(TestCase):
    def test_quantiles_use_family_mass_including_boundary_and_absence(self):
        self.assertEqual(sc.quantiles([0], [1]*4), (0, 0, 0, 1, 1))
        self.assertEqual(sc.quantiles(list(range(10))), (0, 2, 4, 7, 8))
        self.assertIsNone(sc.quantiles([1], [0, None]))
        self.assertIsNone(sc.quantiles([1], []))
        self.assertIsNone(sc.quantiles(None))

    def test_bounds_are_not_point_probabilities(self):
        self.assertEqual(sc.bounds([0]*5, .2), (0, 10))
        self.assertEqual(sc.bounds([.2]*5, .2), (90, 100))
        self.assertEqual(sc.bounds([0, 1, 1, 3, 6], 6), (10, 25))
        self.assertEqual(sc.bounds([0, 1, 1, 3, 6], 1), (75, 90))
        self.assertEqual(sc.brackets([], .2), [])

    def test_distribution_includes_both_limits_and_tracks_heavy_outside(self):
        qs = (0, .1, .2, 1, 6)
        d = sc.distribution([(qs, 0), (qs, 6), (qs, 12)])
        self.assertEqual(d["p10_p90"]["coverage"], 2/3)
        self.assertEqual(d["p10_p90"]["heavy_coverage"], .5)
        self.assertEqual(d["p25_p75"]["coverage"], 0)
        self.assertEqual(d["p25_p75"]["width_mm"], .9)
        self.assertAlmostEqual(d["pinball_mm"]["p90"], 2)
        self.assertIsNone(sc.distribution([])["p25_p75"]["coverage"])

    def test_rescues_compete_with_false_alarms_and_losses(self):
        cells = [(base, candidate, event) for base in (0, 1) for candidate in (0, 1) for event in (0, 1)]
        r = sc.contrast(cells + [(0, 1, 1), (0, 1, 0)])
        self.assertEqual((r["n"], r["events"], r["rescued"], r["lost"]), (10, 5, 2, 1))
        self.assertEqual((r["extra_false"], r["avoided_false"], r["both"], r["neither"]), (2, 1, 1, 1))
        self.assertEqual(r["reference"]["misses"], 3)
        self.assertEqual(r["wn3"]["false_alarms"], 3)


class SkillTests(TestCase):
    def setUp(self):
        self.block = fx.ReceiptTests()
        self.block.setUp()
        self.addCleanup(self.block.doCleanups)
        self.data = self.block.fx.data

    def result(self, cut=END+2*H):
        with patch.object(op, "snapshot", side_effect=AssertionError), \
             patch.object(op, "run_js", side_effect=AssertionError):
            r = wn_skill.report(self.data, cut)
        self.assertFalse(r["publish_allowed"])
        body = json.dumps(r, allow_nan=False, sort_keys=True)
        self.assertNotIn(self.block.sig, body)
        self.assertNotIn("brier", body)
        self.assertNotIn("temperature_c", body)
        text = wn_skill.markdown(r)
        self.assertEqual(text, wn_skill.markdown(json.loads(body)))
        self.assertIn("viés de seleção", text)
        self.assertIn("Emissão desconhecida", text)
        return r["verified"], r["retrospective"]

    def test_agrees_with_receipt_and_history_when_complete(self):
        self.block.apps()
        self.block.record(self.block.sig)
        self.block.archive()
        v, h = self.result()
        self.assertEqual(v["blocks"], wn_verified.report(self.data, END+2*H)["blocks"])
        self.assertEqual(h["common_n"], wn_reference.report(self.data, END+2*H)["common_n"])
        for r in (h, v):
            self.assertEqual(r["ensemble_support"], dict(n=1, rain=1, heavy=1))
            self.assertEqual(r["intensity"]["wn3_mean"]["heavy"]["mae"], 0)
            self.assertEqual(r["gains"]["heavy"]["wn3_mean"]["path"]["delta_mae_mm"], -5.5)
            c = r["events"]["heavy"]["contrasts"]["wn3_p90"]
            self.assertEqual(c["app30"]["rescued"], 1)
            self.assertEqual(c["any_member"]["rescued"], 1)
            self.assertEqual(r["events"]["heavy"]["bounds"][0]["low_pct"], 10)
            self.assertEqual(r["breakdown"]["region"]["Norte"]["heavy"], 1)
            self.assertTrue(r["heavy_cases"][0]["wn3_p90"])
            self.assertEqual(r["wn3"]["p10_p90"]["width_mm"], 12)

    def test_no_replacement_after_change_in_other_cell(self):
        self.block.apps()
        self.block.record(self.block.sig)
        rows = fx.history()
        rows[-1]["values"]["temperature_c"] -= 1
        self.block.archive(rows)
        self.block.archive(delay=2*H)
        v, h = self.result(END+3*H)
        self.assertEqual(v["blocks"]["changed"], 1)
        self.assertEqual(v["outside"]["heavy"], 1)
        self.assertEqual(v["common_n"], 0)
        self.assertEqual(h["common_n"], 1)
        self.assertFalse(v["heavy_cases"])

    def test_pending_then_partial_then_complete_is_never_verified(self):
        self.block.record(self.block.sig)
        self.block.archive(fx.history()[:9])
        self.block.archive(delay=2*H)
        early, _ = self.result(END+H)
        self.assertEqual(early["blocks"]["pending"], 1)
        final, _ = self.result(END+3*H)
        self.assertEqual(final["blocks"]["incomplete"], 1)
        self.assertEqual(final["blocks"]["verified"], 0)

    def test_receipt_keeps_contemporary_app_when_later_snapshot_exists(self):
        self.block.record(self.block.sig)
        self.block.apps()
        self.block.archive()
        self.block.fx.snapshot(.3, ahead=2)
        v, h = self.result()
        self.assertFalse(v["heavy_cases"][0]["app30"])
        self.assertTrue(h["heavy_cases"][0]["app30"])

    def test_verification_uses_exact_return_even_when_files_close_out_of_order(self):
        self.block.record(self.block.sig)
        self.block.apps()
        revised = fx.history(received=END+2*H)
        for row in revised:
            row["values"]["p90_mm"] = 4
        self.block.archive(revised, delay=2*H)
        # O primeiro recebimento demorou mais para fechar. Ambos os blocos
        # têm o mesmo P50 e a mesma média, mas apenas um confere integralmente.
        self.block.archive(fx.history(received=END+H), delay=3*H)
        v, h = self.result(END+4*H)
        self.assertTrue(v["heavy_cases"][0]["wn3_p90"])
        self.assertFalse(h["heavy_cases"][0]["wn3_p90"])
        self.assertEqual(v["wn3"]["p10_p90"]["width_mm"], 12)
        self.assertEqual(h["wn3"]["p10_p90"]["width_mm"], 4)

    def test_partial_quantile_cannot_be_taken_from_later_return(self):
        self.block.apps()
        rows = fx.history()
        for r in rows:
            del r["values"]["p10_mm"]
        self.block.archive(rows)
        self.block.archive(delay=2*H)
        v, h = self.result(END+3*H)
        self.assertEqual(v["opportunities"], 0)
        self.assertEqual(h["common_n"], 0)
        self.assertEqual(h["excluded"]["partial_quantiles"]["heavy"], 1)

    def test_partial_ensemble_and_missing_app_probability_do_not_become_zeros(self):
        self.block.fx.snapshot(None, partial=True)
        self.block.fx.observe(6)
        self.block.archive()
        v, h = self.result()
        self.assertEqual(h["common_n"], 1)
        self.assertIsNone(h["heavy_cases"][0]["any_member"])
        self.assertIsNone(h["heavy_cases"][0]["app30"])
        self.assertEqual(h["ensemble_support"]["n"], 0)
        self.assertNotIn("app30", h["events"]["heavy"]["contrasts"]["wn3_p90"])
        self.assertEqual(h["events"]["heavy"]["contrasts"]["wn3_p90"]["point"]["rescued"], 1)

    def test_zero_and_missing_are_distinct_and_cut_is_locked(self):
        self.block.fx.snapshot(.1)
        self.block.fx.observe(0)
        rows = fx.history()
        for row in rows:
            row["values"].update({k: 0 for k in wn_commit.FIELDS[:6]})
        self.block.archive(rows)
        v, h = self.result()
        self.assertIsNone(v["coverage"]["n"])
        self.assertEqual(h["coverage"]["n"], 1)
        self.assertIsNone(h["coverage"]["heavy"])
        self.assertEqual(h["wn3"]["p10_p90"]["coverage"], 1)
        self.assertEqual(h["intensity"]["wn3_mean"]["mae"], 0)
        cut = wn_verified.LOCK+timedelta(days=3)
        self.assertEqual(wn_skill.report(self.data, cut)["as_of"], s.iso(wn_verified.LOCK))
        with self.assertRaises(ValueError):
            self.result(END.replace(tzinfo=None))
