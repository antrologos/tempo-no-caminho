"""Dias completos e limites temporais, somente com dados simulados."""
from datetime import timedelta
from itertools import product
import json
from unittest import TestCase
from unittest.mock import patch

from . import product_check as trial
from .product_days import overlap, report, sensitivity
from .test_product_report import row


def scored(i, n=5, *, wet=False):
    zero = dict.fromkeys(range(n), 0.)
    rain = dict.fromkeys(range(n), .2)
    return row(i, **trial.score(zero, rain, rain if wet else zero))


class ProductDaysTests(TestCase):
    def setUp(self):
        self.cut = trial.SHIFTS[3] + trial.LAG
        self.enterContext(patch.object(trial, 'now', return_value=self.cut))

    def test_same_start_date_only_and_no_individual_data(self):
        day = scored(0, wet=True)
        day['ignored'] = 'never-print-me'
        rows = [scored(1), scored(3, wet=True), day, dict(day, smoke=True)]
        result = report(rows, self.cut)
        self.assertEqual((result['dias_elegiveis'], result['dias_completos']), (2, 1))
        self.assertEqual(result['dia']['casos'], 5)
        self.assertEqual(result['dia']['Google Weather API']['perdas'], 5)
        self.assertEqual(result['dia']['WeatherNext 3']['detectadas'], 5)
        self.assertEqual(result['noite']['WeatherNext 3']['falsos'], 5)
        self.assertEqual(result['noite']['Google Weather API']['erro_absoluto_medio_mm'], 0)
        self.assertEqual(result['noite']['antecedencia_minutos'], [239, 239])
        self.assertNotIn('never-print-me', json.dumps(result))

    def test_partial_missing_waiting_and_different_dates_do_not_form_pairs(self):
        for records in ([scored(1), scored(2)], [scored(0), scored(1, 4)],
                        [scored(0), row(1)], [scored(0), row(1, state='failed')]):
            result = report(records, self.cut)
            self.assertEqual(result['dias_completos'], 0)
            self.assertIsNone(result['dia'])
            self.assertIsNone(result['noite'])

    def test_only_dates_with_both_checks_due(self):
        start = self.cut - timedelta(seconds=1)
        self.assertEqual(report([scored(2)], start)['dias_elegiveis'], 1)
        with self.assertRaises(ValueError):
            report([scored(2), scored(3)], start)
        with self.assertRaises(ValueError):
            report([scored(2)], self.cut + trial.HOUR)
        self.assertEqual(report([scored(2), scored(3)], self.cut)['dias_completos'], 1)

    def test_duplicate_impossible_and_empty_inputs(self):
        for records in ([], [scored(1), scored(1)], [dict(scored(0), observed_total_mm=5)]):
            with self.assertRaises(ValueError):
                report(records, self.cut)

    def test_sensitivity_removes_whole_dates_and_retains_pair_weights(self):
        first = scored(0, wet=True)
        first['ignored'] = 'never-print-me'
        records = [scored(3, 2), scored(1), first, dict(first, smoke=True)]
        result = sensitivity(records, self.cut)
        self.assertNotIn('never-print-me', json.dumps(result))
        self.assertEqual(result['serie'], 'sensibilidade-por-data-v1')
        all_pairs = result['todos_os_pares']
        self.assertEqual(all_pairs['conjunto']['casos'], 12)
        self.assertEqual(all_pairs['conjunto']['erro_medio_sempre_zero_mm'], .083333)
        self.assertEqual(all_pairs['conjunto']['WeatherNext 3']['erro_absoluto_medio_mm'], .116667)
        omitted = all_pairs['sem_a_data']
        self.assertEqual(set(omitted), {'2026-12-21', '2026-12-22'})
        self.assertEqual(omitted['2026-12-21']['casos'], 2)
        self.assertEqual(omitted['2026-12-21']['Google Weather API']['perdas'], 0)
        self.assertEqual(omitted['2026-12-22']['casos'], 10)
        self.assertEqual(omitted['2026-12-22']['WeatherNext 3']['falsos'], 5)
        self.assertEqual(result['dias_completos']['conjunto'], omitted['2026-12-22'])
        self.assertEqual(result['dias_completos']['sem_a_data'], {})

    def test_sensitivity_no_gaps_as_zero_and_no_future_or_duplicate_scores(self):
        result = sensitivity([row(), row(1, state='failed')], self.cut)
        self.assertIsNone(result['todos_os_pares']['conjunto'])
        old = scored(1)
        del old['observed_total_mm']
        result = sensitivity([old, scored(3)], self.cut)['todos_os_pares']
        self.assertNotIn('erro_medio_sempre_zero_mm', result['conjunto'])
        self.assertEqual(result['sem_a_data']['2026-12-21']['erro_medio_sempre_zero_mm'], 0)
        for rows, cut in [([old, old], self.cut), ([scored(3)], self.cut-timedelta(seconds=1)),
                          ([old], self.cut + trial.HOUR), ([], self.cut)]:
            with self.assertRaises(ValueError):
                sensitivity(rows, cut)

    def test_overlap_sums_bounds_per_shift_and_separates_partial_dates(self):
        dry = dict.fromkeys(range(5), 0.)
        wet = dict.fromkeys(range(5), .2)
        rows = [row(0, **trial.score(wet, dry, dry)), row(1, **trial.score(dry, wet, dry)),
                row(2, **trial.score(dry, dry, wet)), scored(3, 2, wet=True)]
        result = overlap(rows, self.cut)
        self.assertEqual(result['ultima_data'], '2026-12-21')
        full = result['dias_completos']
        self.assertEqual(full, result['ultima_data_completa'])
        self.assertEqual(full['falsos'], dict(casos=10, google=5, wn3=5, em_comum=[0, 0]))
        self.assertIsNone(full['perdas'])
        self.assertEqual(result['todos_os_pares']['perdas'],
                         dict(casos=7, google=7, wn3=5, em_comum=[5, 5]))

    def test_tighter_bound_requires_explicit_zero_not_just_no_rain(self):
        same = dict(a=.2, b=0.)
        entry = row(**trial.score(same, same, dict(a=0., b=0.)))
        def bounds(record):
            return overlap([record], self.cut)['todos_os_pares']['falsos']['em_comum']
        self.assertEqual(bounds(entry), [1, 1])
        del entry['observed_total_mm']
        self.assertEqual(bounds(entry), [0, 1])
        # Com traço, até um falso exclusivo pode empatar no erro absoluto.
        trace = row(**trial.score(same, dict(a=0., b=.2), dict(a=.1, b=.1)))
        self.assertEqual(bounds(trace), [0, 1])

    def test_overlap_never_excludes_actual_coincidences_on_threshold_grid(self):
        values = [0., .199999, .2, .4]
        for amounts in product(values, repeat=6):
            g, w, y = [dict(enumerate(amounts[i:i+2])) for i in (0, 2, 4)]
            entry = row(**trial.score(g, w, y))
            result = overlap([entry], self.cut)['todos_os_pares']
            for key, wet in [('falsos', False), ('perdas', True)]:
                ids = [i for i in y if (y[i] >= .2) == wet]
                if not ids:
                    self.assertIsNone(result[key])
                    continue
                actual = sum((g[i] >= .2) != wet and (w[i] >= .2) != wet for i in ids)
                low, high = result[key]['em_comum']
                self.assertTrue(low <= actual <= high, (key, amounts))

    def test_overlap_rejects_incompatible_wins_and_ignores_unscored(self):
        empty = overlap([row(), row(1, state='failed')], self.cut)
        self.assertIsNone(empty['todos_os_pares'])
        self.assertIsNone(empty['ultima_data_completa'])
        bad = scored(0)
        bad['wins'] = dict(google=0, wn3=0, ties=5)
        with self.assertRaises(ValueError):
            overlap([bad], self.cut)
        with self.assertRaises(ValueError):
            overlap([scored(3)], self.cut - timedelta(seconds=1))
