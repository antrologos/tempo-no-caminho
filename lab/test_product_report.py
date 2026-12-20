"""Comparações de volume em pares completos e cobertura do calendário."""
from datetime import timedelta
from unittest import TestCase

from . import product_check as trial
from .product_report import markdown


def row(i=0, **fields):
    record = dict(start=trial.SHIFTS[i].isoformat().replace('+00:00', 'Z'),
                  state='waiting', google=5, wn3=5, common=5, measured=0, requests=5, n=0)
    return dict(record, **fields)


class ProductReportTests(TestCase):
    def test_empty_calendar_and_sources(self):
        text = markdown([], trial.FIRST)
        self.assertIn('Ainda não há casos comparáveis', text)
        self.assertIn('21/12/2026 às 21h00 de Brasília (22/12/2026 às 00h00 UTC)', text)
        self.assertNotIn('Última conferência', text)
        self.assertNotIn('| Google Weather API |', text)
        for term in ('© 2024-6 Google LLC', 'Cemaden', 'Open-Meteo', 'PRODUTOS.md'):
            self.assertIn(term, text)

    def test_smoke_never_counts(self):
        test = row(smoke=True, state='readiness', common=3, google=3)
        text = markdown([test, row(state='failed', google=0, wn3=0, common=0)], trial.FIRST+trial.LAG)
        self.assertIn('Google em 3/5', text)
        self.assertIn('nos turnos do teste · 5.', text)
        self.assertIn('falha na coleta', text)
        self.assertIn('0 tinham as duas previsões', text)
        self.assertIn('Ainda não há casos', text)
        self.assertIn('22/12/2026 às 12h00 UTC', text)

    def test_weighted_pairs_no_individual_content(self):
        a = trial.score({'a': 2, 'b': 0}, {'a': 0, 'b': 1}, {'a': 0, 'b': 1})
        b = trial.score({'a': 1, 'b': 1, 'c': 1}, {'a': 2, 'b': 0, 'c': 1},
                        {'a': 1, 'b': 1, 'c': 1})
        rows = [row(1, measured=3, **b), row(0, measured=2, secret='never-print-me', **a),
                row(0, smoke=True, measured=3, **b)]
        text = markdown(rows, trial.FIRST+trial.LAG+timedelta(hours=12))
        self.assertIn('5 casos comparáveis', text)
        self.assertIn('Dos 10 casos previstos', text)
        self.assertIn('| Google Weather API | 0,60 | 0,20 | 2 |', text)
        self.assertIn('| WeatherNext 3 | 0,40 | 0,00 | 2 |', text)
        self.assertIn('Houve um empate.', text)
        self.assertIn('| Google Weather API | 3 | 1 | 1 | 0 |', text)
        self.assertIn('| WeatherNext 3 | 3 | 0 | 1 | 1 |', text)
        self.assertNotIn('never-print-me', text)

    def test_insufficient_and_delayed(self):
        text = markdown([row(n=1, state='insufficient', measured=1), row(1)],
                        trial.FIRST+trial.LAG)
        self.assertIn('dados insuficientes', text)
        self.assertIn('aguardando medições', text)
        self.assertIn('0 entraram na comparação', text)
        self.assertNotIn('Erro médio absoluto', text)

    def test_calendar_ends_without_another_promise_or_duplicate(self):
        end = trial.SHIFTS[-1]+trial.LAG
        text = markdown([row(-1, state='expired')], end)
        self.assertIn('prazo expirado', text)
        self.assertIn('300 casos previstos', text)
        self.assertNotIn('Próxima conferência', text)
        with self.assertRaises(ValueError):
            markdown([row(),row()], end)
