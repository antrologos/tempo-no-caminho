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
        self.assertIn('22/12/2026 às 09h00 de Brasília (22/12/2026 às 12h00 UTC)', text)
        self.assertNotIn('Próxima conferência', text)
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
        # O turno das 19h também já passou da margem de coleta e não foi registrado.
        self.assertIn('23/12/2026 às 00h00 UTC', text)

    def test_failed_first_shift_will_not_be_checked(self):
        at = trial.FIRST - timedelta(hours=4)
        failed = row(state='failed', google=0, common=0)
        text = markdown([failed], at)
        self.assertIn('Não há turno aguardando conferência', text)
        self.assertNotIn('21/12/2026 às 21h00', text)
        self.assertIn('22/12/2026 às 09h00', text)
        with_pair = markdown([failed, row(1)], trial.SHIFTS[1]-timedelta(hours=1))
        self.assertIn('Próxima conferência a partir de 22/12/2026 às 09h00', with_pair)
        self.assertNotIn('21/12/2026 às 21h00 de Brasília', with_pair)

    def test_due_and_missing_shifts_do_not_mask_waiting(self):
        text = markdown([row(1), row()], trial.FIRST + trial.LAG)
        self.assertIn('Conferência pendente desde 21/12/2026 às 21h00', text)
        self.assertNotIn('Próxima conferência', text)
        pending = markdown([row(1)], trial.FIRST + trial.LAG)
        self.assertIn('sem registro', pending)
        self.assertIn('Próxima conferência a partir de 22/12/2026 às 09h00', pending)

    def test_missed_collection_is_distinct_from_product_failure_before_scoring(self):
        rows = [row(state='failed', google=0, common=0), row(1)]
        before = markdown(rows, trial.SHIFTS[2]-timedelta(seconds=1))
        self.assertNotIn('sem registro de coleta', before)
        after = markdown(rows, trial.SHIFTS[2])
        self.assertIn('sem registro de coleta · 1', after)
        self.assertIn('Último início em 22/12/2026 às 07h00', after)
        self.assertIn('Próxima conferência a partir de 22/12/2026 às 09h00', after)
        self.assertIn('Dos 5 casos previstos', after)

    def test_day_night_coverage_counts_only_due_pairs_and_reports_gaps(self):
        zero = {'a': 0., 'b': 0.}
        records = [row(state='failed', google=0, common=0),
                   row(1, **trial.score(zero, zero, zero)),
                   row(3, **trial.score(zero, zero, {'a':.2, 'b':0.}))]
        at = trial.SHIFTS[3]+trial.LAG
        text = markdown(records, at)
        self.assertIn('| 07h às 19h | 2 | 1 | 1 | 0 / 10 | — |', text)
        self.assertIn('| 19h às 07h | 2 | 0 | 0 | 4 / 10 | 1 |', text)
        before = markdown(records, at-timedelta(seconds=1))
        self.assertIn('| 19h às 07h | 1 | 0 | 0 | 2 / 5 | 0 |', before)
        self.assertIn('2 casos comparáveis', before)

    def test_check_deadline_from_capture_not_shift_start(self):
        start = trial.SHIFTS[1]
        began = start - timedelta(hours=3, minutes=11) + timedelta(seconds=38)
        records = [row(1, began=began.isoformat())]
        at = began + trial.TTL
        self.assertIn('concluir antes de 22/12/2026 às 14h49min38s', markdown(records, start))
        self.assertIn('Prazo encerrado', markdown(records, at))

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
        self.assertIn('todas as ocorrências de chuva (4)', text)
        self.assertIn('dessa referência seria 0,80 mm', text)
        del rows[1]['observed_total_mm']
        self.assertIn('indisponível por falta de totais antigos',
                      markdown(rows, trial.FIRST+trial.LAG+timedelta(hours=12)))
        self.assertNotIn('never-print-me', text)

    def test_reference_uses_paired_gauges_only_and_keeps_cut(self):
        a = trial.score({'a': .2, 'b': 1}, {'a': 0, 'b': .1},
                        {'a': .19999999, 'b': .1, 'unmatched': 99})
        self.assertAlmostEqual(a['observed_total_mm'], .3)
        at = trial.FIRST + trial.LAG
        text = markdown([row(**a)], at)
        self.assertIn('ocorrências de chuva (1)', text)
        self.assertIn('dessa referência seria 0,15 mm', text)
        self.assertNotIn('observed_total_mm', trial.score({'a': 1}, {'a': 1}, {'a': 4}))
        a['scores']['wn3']['miss'] = 0
        with self.assertRaises(ValueError):
            markdown([row(**a)], at)

    def test_dry_observations_are_distinct_from_no_measurement(self):
        zero = {'a': 0, 'b': 0}
        at = trial.FIRST + trial.LAG
        self.assertIn('dessa referência seria 0,00 mm',
                      markdown([row(**trial.score(zero,zero,zero))], at))
        self.assertNotIn('Prever sempre zero', markdown([row(state='missing')], at))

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
