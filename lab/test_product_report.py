"""Comparações de volume em pares completos e cobertura do calendário."""
from datetime import timedelta
from unittest import TestCase

from . import product_check as trial
from .product_report import markdown


def row(i=0, **fields):
    start = trial.SHIFTS[i]
    record = dict(start=trial.s.iso(start),
                  state='waiting', google=5, wn3=5, common=5, measured=0, requests=5, n=0)
    if fields.get('state') == 'scored':
        record.update(created=trial.s.iso(start-timedelta(hours=4)),
                      began=trial.s.iso(start-timedelta(hours=4)),
                      frozen=trial.s.iso(start-timedelta(hours=4)+timedelta(seconds=12)),
                      checked=trial.s.iso(start+trial.LAG), measured=fields['n'])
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
        with self.assertRaisesRegex(ValueError, 'posterior ao corte'):
            markdown(records, at-timedelta(seconds=1))
        before = markdown(records[:-1]+[row(3)], at-timedelta(seconds=1))
        self.assertIn('| 19h às 07h | 1 | 0 | 0 | 2 / 5 | 0 |', before)
        self.assertIn('2 casos comparáveis', before)
        self.assertIn('Só há resultados das 19h às 07h', before)
        self.assertIn('239 minutos', before)

    def test_cutoff_is_when_checked_even_if_shift_is_already_due(self):
        zero = {'a': 0., 'b': 0.}
        at = trial.FIRST + trial.LAG
        record = row(**trial.score(zero, zero, zero),
                     checked=trial.s.iso(at+timedelta(minutes=46)))
        with self.assertRaisesRegex(ValueError, 'posterior ao corte'):
            markdown([record], at)
        self.assertIn('2 casos comparáveis', markdown([record], at+timedelta(minutes=46)))
        for field in ('created', 'began', 'frozen'):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'posterior ao corte'):
                markdown([row(**{field: trial.s.iso(at+trial.HOUR)})], at)

    def test_scores_must_be_consistent_with_pairs_and_window(self):
        zero = {'a': 0., 'b': 0.}
        at = trial.FIRST + trial.LAG
        original = row(**trial.score(zero, zero, zero))
        for change in (dict(n=1), dict(n=6), dict(measured=1), dict(common=1),
                       dict(observed_total_mm=float('nan')), dict(observed_total_mm=-1),
                       dict(created=original['frozen']),
                       dict(wins=dict(google=1, wn3=1, ties=1)),
                       dict(checked=trial.s.iso(at-timedelta(seconds=1))),
                       dict(checked=trial.s.iso(trial.expires(original))),
                       dict(frozen=trial.s.iso(trial.FIRST))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                markdown([dict(original, **change)], at+24*trial.HOUR)
        original['scores']['wn3']['dry'] += 1
        with self.assertRaises(ValueError):
            markdown([original], at)

    def test_observed_sum_respects_the_number_of_rain_events(self):
        at = trial.FIRST + trial.LAG
        for values, impossible in [([.2, .2], 0), ([.2, .2, 0], .399999),
                                   ([0, 0], .4), ([.199999, .199999], .399999)]:
            obs = dict(enumerate(values))
            entry = row(**trial.score(obs, obs, obs))
            with self.subTest(values=values):
                markdown([entry], at)
                with self.assertRaisesRegex(ValueError, 'ocorrências de chuva'):
                    markdown([dict(entry, observed_total_mm=impossible)], at)

    def test_observed_sum_handles_rounding_mixed_events_and_legacy(self):
        at = trial.FIRST + trial.LAG
        for values in ([.2, .2, .2], [.1999994, .1999994], [.1999999, 0],
                       [0, .199999, 80.4], [0, 0]):
            obs = dict(enumerate(values))
            entry = row(**trial.score(obs, obs, obs))
            with self.subTest(values=values):
                entry['observed_total_mm'] = round(entry['observed_total_mm'], 6)
                markdown([entry], at)
                del entry['observed_total_mm']
                self.assertIn('indisponível por falta de totais antigos', markdown([entry], at))

    def test_signal_count_bounds_bias_for_each_source(self):
        for key in trial.PRODUCTS:
            for value, measured, invalid in ((.2, 0., .399999), (.199999, 1., -1.600001)):
                with self.subTest(key=key, value=value):
                    forecast = dict(a=value, b=value)
                    entry = row(**trial.score(forecast, forecast, dict(a=measured, b=measured)))
                    markdown([entry], trial.FIRST + trial.LAG)
                    entry['scores'][key].update(absolute=abs(invalid), bias=invalid)
                    with self.assertRaisesRegex(ValueError, 'Viés incompatível'):
                        markdown([entry], trial.FIRST + trial.LAG)

    def test_each_false_or_miss_requires_a_distinct_step_even_without_total(self):
        for key in trial.PRODUCTS:
            for value, measured in ((.2, .199999), (.199999, .2)):
                for legacy in (True, False):
                    with self.subTest(key=key, value=value, legacy=legacy):
                        forecast = dict(a=value, b=value)
                        entry = row(**trial.score(forecast, forecast, dict(a=measured, b=measured)))
                        if legacy:
                            del entry['observed_total_mm']
                        markdown([entry], trial.FIRST + trial.LAG)
                        for delta in (0., value - measured, 2 * (measured - value)):
                            entry['scores'][key].update(absolute=abs(delta), bias=delta)
                            with self.assertRaisesRegex(ValueError, 'falsos sinais ou perdas'):
                                markdown([entry], trial.FIRST + trial.LAG)

    def test_minimum_overlap_in_the_fixed_panel(self):
        zero = {'a': 0., 'b': 0.}
        at = trial.FIRST + trial.LAG
        # Em cinco locais, duas fontes com quatro respostas coincidem em pelo
        # menos três. Com quatro medições, sobram pelo menos dois pares.
        valid = row(google=4, wn3=4, common=3, measured=4, **trial.score(zero, zero, zero))
        self.assertIn('2 casos comparáveis', markdown([valid], at))
        for change in (dict(common=2), dict(measured=5)):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Número de pares'):
                markdown([dict(valid, **change)], at)

    def test_stored_seconds_use_same_boundary_as_close(self):
        zero = {'a': 0., 'b': 0.}
        original = row(**trial.score(zero, zero, zero))
        at = trial.FIRST + trial.LAG
        # 179,3 segundos reais podem ocupar 180 segundos no arquivo.
        began = trial.utc(original['began']) + timedelta(milliseconds=900)
        frozen = began + timedelta(seconds=179.3)
        original['frozen'] = trial.s.iso(frozen)
        self.assertIn('2 casos comparáveis', markdown([original], at))
        original['frozen'] = trial.s.iso(frozen + timedelta(seconds=1))
        with self.assertRaises(ValueError):
            markdown([original], at)
        del original['checked']
        with self.assertRaisesRegex(ValueError, 'sem horário'):
            markdown([original], at)

    def test_different_turns_use_their_own_wet_and_dry_denominators(self):
        dry = {'a': 0., 'b': 0.}
        wet = {'a': 1., 'b': 1.}
        rows = [row(**trial.score(dry, wet, wet)),
                row(1, **trial.score(dry, wet, dry))]
        text = markdown(rows, trial.SHIFTS[1]+trial.LAG)
        self.assertIn('| 07h às 19h | Google Weather API | 1,00 | — | 2 / 2 |', text)
        self.assertIn('| 19h às 07h | WeatherNext 3 | 1,00 | 2 / 2 | — |', text)
        self.assertNotIn('Só há resultados', text)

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

    def test_volume_components_do_not_cancel_when_bias_is_zero(self):
        obs = {'a': 2, 'b': 4}
        score = trial.score({'a': 4, 'b': 2}, obs, obs)
        text = markdown([row(**score)], trial.FIRST + trial.LAG)
        self.assertIn('| Google Weather API | 2 | 0 | 0 | 0 |', text)
        self.assertIn('| Google Weather API | 2,00 | 0,00 | 0 |', text)
        self.assertIn('| Google Weather API | 1,00 | 1,00 |', text)
        self.assertIn('| WeatherNext 3 | 0,00 | 0,00 |', text)

    def test_volume_components_use_all_pairs_before_rounding(self):
        # Dois e três pares. O turno sem chuva não deve receber o mesmo peso
        # do outro turno. Nenhum registro pendente ou de conexão entra no cálculo.
        dry = {'a': 0., 'b': 0.}
        wet = {'a': 1., 'b': 1., 'c': 1.}
        a = row(**trial.score({'a': 2., 'b': 0.}, dry, dry))
        b = row(1, **trial.score({'a': 0., 'b': 1., 'c': 1.},
                                 {'a': .985, 'b': 1., 'c': 1.024}, wet))
        text = markdown([a, b, row(2), dict(a, smoke=True)], trial.SHIFTS[2] + trial.LAG)
        self.assertIn('| Google Weather API | 0,40 | 0,20 |', text)
        self.assertIn('| WeatherNext 3 | 0,00 | 0,00 |', text)
        self.assertIn('pelos mesmos 5 casos', text)

    def test_invalid_error_parts_and_old_totals(self):
        at = trial.FIRST + trial.LAG
        dry = {'a': 0., 'b': 0.}
        for change in (dict(absolute=True), dict(bias=False), dict(absolute='0'),
                       dict(absolute=.2, bias=-.2)):
            record = row(**trial.score(dry, dry, dry))
            record['scores']['google'].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                markdown([record], at)
        record = row(**trial.score(dry, dry, {'a': .1, 'b': .2}))
        record['observed_total_mm'] = .3
        self.assertIn('| Google Weather API | 0,00 | 0,15 |', markdown([record], at))
        del record['observed_total_mm']
        self.assertIn('| Google Weather API | 0,00 | 0,15 |', markdown([record], at))

    def test_volume_components_are_absent_without_scored_pairs(self):
        text = markdown([row(state='insufficient', n=1, measured=1)], trial.FIRST + trial.LAG)
        self.assertNotIn('Déficit médio', text)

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

    def test_expiration_before_newer_score_is_visible_but_not_scored(self):
        began = trial.s.iso(trial.FIRST-4*trial.HOUR)
        lost = row(state='expired', created=began, began=began, frozen=began)
        limit = trial.expires(lost)
        with self.assertRaisesRegex(ValueError, 'Expiração'):
            markdown([lost], limit)
        lost['checked'] = trial.s.iso(limit)
        with self.assertRaisesRegex(ValueError, 'posterior ao corte'):
            markdown([lost], limit-timedelta(seconds=1))
        self.assertIn('Ainda não há casos', markdown([lost], limit))
        with self.assertRaisesRegex(ValueError, 'posterior ao corte'):
            markdown([dict(lost, checked=trial.s.iso(limit+trial.HOUR))], limit)
        for patch in [dict(n=1), dict(common=1), dict(common=4), dict(google=4), dict(scores={}),
                      dict(checked=trial.s.iso(limit-trial.HOUR)), dict(frozen=trial.s.iso(trial.FIRST))]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                markdown([dict(lost, **patch)], limit)
        zero = {'a': 0., 'b': 0.}
        newer = row(1, **trial.score(zero, zero, zero))
        text = markdown([newer, lost], trial.SHIFTS[1]+trial.LAG)
        self.assertIn('07h às 19h · 1 turno · 5 casos com as duas previsões', text)
        self.assertIn('2 casos comparáveis', text)
        self.assertIn('Só há resultados das 19h às 07h', text)
        self.assertNotIn('Conferências fora do prazo', markdown([newer], trial.SHIFTS[1]+trial.LAG))

    def test_first_expiration_requires_the_publication_cut(self):
        began = '2026-12-24T05:55:47Z'
        record = row(6, state='expired', created=began, began=began, frozen=began, run='51521883330')
        published = trial.utc('2026-12-25T05:50:07Z')
        with self.assertRaisesRegex(ValueError, 'Expiração'):
            markdown([record], published-timedelta(seconds=1))
        self.assertIn('Conferências fora do prazo', markdown([record], published))
        with self.assertRaisesRegex(ValueError, 'Expiração'):
            markdown([dict(record, run='other')], published)

    def test_calendar_ends_without_another_promise_or_duplicate(self):
        began = trial.s.iso(trial.SHIFTS[-1]-4*trial.HOUR)
        end = trial.SHIFTS[-1]+19*trial.HOUR
        text = markdown([row(-1, state='expired', created=began, began=began,
                             frozen=began, checked=trial.s.iso(end))], end)
        self.assertIn('prazo expirado', text)
        self.assertIn('300 casos previstos', text)
        self.assertNotIn('Próxima conferência', text)
        with self.assertRaises(ValueError):
            markdown([row(),row()], end)
