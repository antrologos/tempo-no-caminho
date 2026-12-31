"""Dias completos e limites temporais, somente com dados simulados."""
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import product_check as trial
from .product_days import report, sensitivity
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
