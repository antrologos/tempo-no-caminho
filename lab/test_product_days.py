"""Dias completos e limites temporais, somente com dados simulados."""
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import product_check as trial
from .product_days import report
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
