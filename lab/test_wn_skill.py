"""Ensaios locais com previsões sintéticas e sem acesso ao fornecedor."""
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import operational as op, sources as s, test_wn_verified as fx
from . import wn_commit, wn_reference, wn_shadow, wn_skill, wn_skill_scores as sc, wn_verified

END, H = fx.END, fx.H


class ScoreTests(TestCase):
    def test_frozen_model_uses_mean_and_p90_and_conditional_probability(self):
        model = dict(rain=[0, 1, 0], conditional=[0, 0, 1])
        rain, heavy = wn_shadow.predict(model, .2, .6)
        self.assertAlmostEqual(rain, 2/3)
        self.assertAlmostEqual(heavy, (2/3)*(4/5))
        self.assertEqual(wn_shadow.predict(model, 0, 0), (.5, .25))
        for v in (None, -1, float("nan")):
            with self.assertRaises(ValueError):
                wn_shadow.predict(model, 0, v)

    def test_invalid_rule_is_rejected(self):
        for bad in (dict(cutoff=1), dict(rain=[0, 1]), dict(conditional=[0, False, 1])):
            rule = dict(cutoff=.4, rain=[0]*3, conditional=[0]*3) | bad
            with patch.object(wn_shadow, "FROZEN") as f:
                f.read_text.return_value = json.dumps({"wn3": rule})
                with self.assertRaises(ValueError):
                    wn_shadow.frozen()

    def test_window_needs_five_hours_from_one_station(self):
        samples = {("A", END + i*H): v for i, v in enumerate([0, .4, .5, 1, 2], -2)}
        self.assertEqual(wn_shadow._window(samples, "A", END), (.5, 2))
        samples["B", END + 2*H] = samples.pop(("A", END + 2*H))
        self.assertIsNone(wn_shadow._window(samples, "A", END))
        samples["A", END + 2*H] = -1
        self.assertIsNone(wn_shadow._window(samples, "A", END))

    def test_transfer_uses_triple_intersection_and_reports_brier(self):
        row = dict(mm=1, rain=.45, heavy=.05, app=dict(rain=.3, heavy=None),
                   combo=dict(rain=.46, heavy=.25))
        rows = [row, dict(row, mm=0, rain=.44, app=dict(rain=.2, heavy=0)),
                dict(row, mm=10, combo=None)]
        z = wn_shadow._transfer(rows, .45, .46)
        self.assertEqual(z["missing_windows"], 1)
        rain = z["rain"]
        self.assertEqual((rain["n"], rain["events"]), (2, 1))
        self.assertEqual(rain["vs_path"]["combined"], rain["vs_wn3"]["combined"])
        self.assertEqual(rain["vs_wn3"]["delta_false"], 1)
        self.assertEqual(rain["vs_path"]["delta_misses"], 0)
        self.assertAlmostEqual(rain["brier"]["combined"], (.54**2 + .46**2)/2)
        self.assertEqual(z["heavy5"]["n"], 1)
        self.assertEqual(z["heavy5"]["vs_wn3"]["combined"]["false_alarms"], 1)
        self.assertEqual(z["heavy30"]["vs_wn3"]["combined"]["false_alarms"], 0)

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
        # Apenas os modelos congelados fornecem probabilidades de WN3.
        self.assertNotIn("brier", json.dumps(r["retrospective"]))
        self.assertNotIn("brier", json.dumps({k: v for k, v in r["verified"].items() if k != "shadow"}))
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
        self.assertNotIn("shadow", h)
        self.assertEqual(v["shadow"]["forward"]["n"], 0)
        self.assertEqual(v["shadow"]["pilot"]["n"], 1)
        self.assertEqual(v["shadow"]["without_snapshot"], 9)
        self.assertEqual(v["shadow"]["pilot"]["transfer"]["missing_windows"], 1)
        self.assertIsNone(v["shadow"]["pilot"]["transfer"]["rain"]["brier"]["combined"])
        # Os volumes sozinhos não bastam para reproduzir os códigos de chuva.
        self.assertEqual(v["shadow"]["pilot"]["comparisons"]["heavy5_vs_path"]["n"], 0)
        self.assertEqual(v["shadow"]["pilot"]["comparisons"]["heavy5_vs_point"]["n"], 0)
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
        self.assertEqual(v["shadow"]["confirmed"], 0)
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
        c = v["shadow"]["pilot"]["comparisons"]["heavy30_vs_path6"]
        self.assertEqual(c["reference"]["misses"], 1)

    def test_frozen_rule_uses_only_earlier_snapshot_for_app_replay(self):
        self.block.record(self.block.sig)
        sample = self.block.fx.sample

        def with_codes(decision, model, values):
            # Lote contemporâneo com indicação de pancada forte nos dois apps.
            # A fotografia posterior não tem códigos.
            if model in op.MODELS:
                values = dict(values, weather_code=82)
            return sample(decision, model, values)

        with patch.object(self.block.fx, "sample", with_codes):
            self.block.apps()
        self.block.fx.snapshot(.3, ahead=2)
        self.block.archive()
        model = dict(cutoff=.5, rain=[0]*3, conditional=[0]*3)
        with patch.object(wn_shadow, "START", fx.DECISION), patch.object(wn_shadow, "frozen", return_value=model):
            v, _ = self.result()
        result = v["shadow"]
        self.assertEqual(result["pilot"]["n"], 0)
        c = result["forward"]["comparisons"]
        self.assertEqual(c, result["forward"]["by_lead"]["1-3h"])
        self.assertEqual(c["rain_vs_path30"]["both"], 1)  # igualdade no corte
        self.assertEqual(c["heavy5_vs_path6"]["rescued"], 1)
        for source in ("path", "point"):
            self.assertEqual(c["heavy5_vs_" + source]["both"], 1)
            self.assertEqual(c["heavy30_vs_" + source]["delta_misses"], 1)

    def test_missing_measurement_is_not_scored_as_dry(self):
        self.block.record(self.block.sig)
        self.block.fx.snapshot(.4)
        self.block.archive()
        v, _ = self.result()
        self.assertEqual(v["shadow"]["without_gauge"], 1)
        self.assertEqual(v["shadow"]["pilot"]["n"], 0)

    def test_transfer_uses_archived_gfs_peak_and_mean_wn3(self):
        self.block.record(self.block.sig, received=END-4*H, j=2)
        save = fx.collect.save

        def with_neighbors(path, name, rows, requests, errors, decision, **opts):
            center = next(r for r in rows if r["model"] == "gfs_seamless")
            for i in (-2, -1, 1, 2):
                t = END + i*H
                rows.append(dict(center, interval_start=s.iso(t-H), valid_at=s.iso(t),
                                 values=dict(precipitation_mm=7 if i == 2 else 0)))
            return save(path, name, rows, requests, errors, decision, **opts)

        with patch.object(fx.collect, "save", with_neighbors):
            self.block.fx.snapshot(.1, ahead=4)
        self.block.fx.observe(6)
        self.block.archive()
        v, _ = self.result(END + 1.5*H)
        # O lote contém a previsão de t+2 mesmo antes de terminar a hora vizinha.
        z = v["shadow"]["pilot"]["transfer"]
        self.assertEqual(z["rain"]["n"], 1)
        self.assertEqual(v["shadow"]["pilot"]["transfer_by_lead"]["1-3h"], z)
        self.assertEqual(v["shadow"]["pilot"]["transfer_by_hour_utc"]["00-06"], z)
        # Valores de retrospective.decision.probabilities no corte efa91b2.
        # GFS na hora = 0,5 mm, máximo = 7 mm, WN3 médio = 6 mm e P90 = 12 mm.
        rain, heavy = .936248955105286, .3598097038622022
        self.assertAlmostEqual(z["rain"]["brier"]["combined"], (1-rain)**2)
        self.assertAlmostEqual(z["heavy30"]["brier"]["combined"], (1-heavy)**2)
        self.assertAlmostEqual(z["rain"]["brier"]["wn3"], (1-.8878682659470303)**2)
        self.assertAlmostEqual(z["heavy30"]["brier"]["wn3"], (1-.28553427777745793)**2)
        self.assertEqual(z["rain"]["vs_wn3"]["cutoff"], .46)
        self.assertEqual(z["rain"]["vs_wn3"]["reference_cutoff"], .45)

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
