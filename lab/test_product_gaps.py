"""Reprodução das lacunas com dados sintéticos e sem consultas."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import cemaden, collect, product_check as trial, product_rain as rain, sources
from .product_gaps import audit

T, H = trial.FIRST, trial.HOUR


class Gaps(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(trial, 'now', return_value=T+400*H))
        (self.root/'turnos').mkdir()
        (self.root/'data').mkdir()
        (self.root/'turnos/conexao.json').write_text('{}')
        self.site = rain.panel()[0]

    def shift(self, i, state, n=0, **extra):
        start = trial.SHIFTS[i]
        row = dict(start=sources.iso(start), smoke=False, state=state,
                   created=sources.iso(start-3*H), n=n, **extra)
        if state == 'scored':
            dry = dict.fromkeys(rain.IDS[:n], 0.)
            row.update(trial.score(dry, dry, dry), began=row['created'], frozen=row['created'],
                       common=5, google=5, wn3=5, measured=n)
            row.setdefault('checked', sources.iso(start+trial.LAG))
        (self.root/'turnos'/(trial.name(start)+'.json')).write_text(json.dumps(row))

    def save(self, hour, data, **extra):
        when = T+hour*H
        path = self.root/'data'/when.strftime('%Y/%m/%d/cemaden-%H.json')
        rows = []
        for offset, mm in data:
            end = T+offset*H
            p = self.site
            row = sources.station_record(p, 'CEMADEN', p['station_id'], p['latitude'],
                                         p['longitude'], None, end, when)
            row.update(model='pluviometro', duration_minutes=60, interval_start=sources.iso(end-H),
                       quality='ok' if mm is not None else 'missing', values={'precipitation_mm': mm})
            row.update(extra)
            rows.append(row)
        collect.save(path, 'cemaden', rows, [], [], when, panel=cemaden.PANEL)
        return path

    def result(self, hour=15):
        return audit(self.root, self.root, T+hour*H)

    def test_boundaries_and_strong_hour(self):
        self.shift(0, 'failed')
        self.save(15, enumerate([10, .1, .1]+[0]*10+[8]))
        self.assertEqual(self.result(13)['dia']['casos_excluidos'], 0)
        d = self.result()['dia']
        self.assertEqual((d['casos_excluidos'], d['completos'], d['chuva_12h']), (5,1,1))
        self.assertEqual(d['horas_fortes_em_completos'], 0)
        self.save(16, [(12, 6), (1, 7)])
        d = self.result(16)['dia']
        self.assertEqual((d['completos_com_hora_forte'], d['horas_fortes_em_completos']), (1,2))
        self.assertEqual(self.result()['dia']['horas_fortes_em_completos'], 0)
        self.assertNotIn(self.site['point_id'], json.dumps(d))

    def test_missing_and_invalid_revisions(self):
        self.save(14, [(i, 0) for i in range(1,13)])
        self.assertEqual(self.result(14)['dia']['chuva_12h'], 0)
        self.save(15, [(12,None), (2,501), (9,False)])
        d = self.result()['dia']
        self.assertEqual((d['completos'], d['horas_validas']), (0,9))
        self.assertEqual(d['estados']['sem_registro'], 1)
        self.assertIsNone(d['chuva_12h'])

    def test_reject_bad_hours_and_flags(self):
        self.save(13, [(12, 3)])  # Só uma hora de estabilização
        self.save(14, [(1, 8)], quality_flags={'rain': True})
        self.save(15, [(2, 9)], observed_at=sources.iso(T+H))
        self.save(16, [(3, 7)], diagnostic_only=True)
        self.save(17, [(4, 5)], duration_minutes=30)
        self.assertEqual(self.result(17)['dia']['horas_validas'], 0)

    def test_conflicting_revisions_and_site_mismatch(self):
        self.save(14, [(1, 0), (1, 1)])
        with self.assertRaisesRegex(ValueError, 'simultâneas'):
            self.result()
        self.save(13, [(1, 0)], station_id='outra')
        with self.assertRaisesRegex(ValueError, 'Estação'):
            self.result()

    def test_partial_and_unresolved_shifts_do_not_identify_gaps(self):
        for i, state in enumerate(('scored','waiting','reserved','missing','insufficient')):
            self.shift(i, state, 3 if i == 0 else 0)
        r = self.result(63)
        self.assertEqual(r['selecao_v1']['casos_sem_classificacao'], 25)
        self.assertIsNone(r['selecao_v1']['fracao_mm_excluida_nos_completos'])
        self.assertEqual(r['dia']['estados']['scored_partial'], 1)
        self.assertEqual(r['noite']['estados']['waiting'], 1)
        self.assertEqual(r['dia']['casos_excluidos']+r['noite']['casos_excluidos'], 0)
        self.assertIsNone(r['noite']['horas_fortes_em_completos'])

    def test_expiration_is_separate_and_cannot_appear_early(self):
        began = sources.iso(T-3*H)
        fields = dict(began=began, frozen=began, common=4, google=4, wn3=5)
        self.shift(0, 'expired', checked=sources.iso(T+20*H), **fields)
        self.save(15, [(i, 6 if i == 12 else 0) for i in range(1,13)])
        with self.assertRaises(ValueError):
            self.result(19)
        report = self.result(20)
        self.assertEqual(report['dia']['estados']['expired'], 1)
        self.assertEqual(report['dia']['casos_excluidos'], 0)
        self.assertIsNone(report['dia']['chuva_12h'])
        self.assertIsNone(report['expirados']['noite']['chuva_12h'])
        expired = report['expirados']['dia']
        self.assertEqual((expired['casos_excluidos'], expired['completos'],
                          expired['chuva_12h'], expired['horas_fortes_em_completos']), (5,1,1,1))
        self.shift(0, 'expired', checked=sources.iso(T+21*H), **fields)
        with self.assertRaises(ValueError):
            self.result(20)
        self.save(21, [(1,None)])
        self.assertIsNone(self.result(21)['expirados']['dia']['chuva_12h'])

    def test_missing_night_is_not_dry(self):
        self.shift(0, 'scored', 5)
        self.save(26, [(i, 1) for i in range(13,24)])
        n = self.result(26)['noite']
        self.assertEqual((n['casos_excluidos'], n['horas_validas'], n['completos']), (5,11,0))
        self.assertIsNone(n['chuva_12h'])
        self.save(27, [(24, 0)])
        self.assertEqual(self.result(27)['noite']['chuva_12h'], 1)

    def test_unknown_state_and_late_snapshot(self):
        self.shift(0, 'unknown')
        with self.assertRaises(ValueError):
            self.result()
        self.shift(0, 'scored', 5, checked=sources.iso(T+16*H))
        with self.assertRaises(ValueError):
            self.result()

    def test_selection_same_archive_in_both_groups_and_late_revisions(self):
        self.shift(0, 'scored', 5)  # O resultado original usou apenas medições secas.
        self.shift(1, 'failed')
        self.save(14, [(i, 2 if i == 2 else 0) for i in range(1, 13)])
        self.save(26, [(i, 6 if i == 24 else 0) for i in range(13, 25)])
        original = self.result(26)['selecao_v1']
        self.assertEqual(original['incluidos']['soma_mm'], 2)
        self.assertEqual(original['excluidos']['soma_mm'], 6)
        self.assertEqual(original['excluidos']['completos_com_hora_forte'], 1)
        self.assertEqual(original['incluidos']['casos'], 5)
        self.assertEqual(original['incluidos']['completos'], 1)
        self.assertEqual(original['fracao_mm_excluida_nos_completos'], .75)
        self.save(27, [(2, None), (24, 3)])
        revised = self.result(27)['selecao_v1']
        self.assertIsNone(revised['incluidos']['soma_mm'])
        self.assertEqual(revised['excluidos']['soma_mm'], 3)
        self.assertIsNone(revised['fracao_mm_excluida_nos_completos'])
        self.assertEqual(self.result(26)['selecao_v1'], original)

    def test_selection_zero_denominator_and_expiration(self):
        self.shift(0, 'scored', 5)
        began = sources.iso(T+9*H)
        self.shift(1, 'expired', checked=sources.iso(T+32*H), began=began,
                   frozen=began, common=5, google=5, wn3=5)
        self.save(26, [(i, 0) for i in range(1, 25)])
        dry = self.result(32)['selecao_v1']
        self.assertEqual(dry['incluidos']['soma_mm'], 0)
        self.assertEqual(dry['excluidos']['soma_mm'], 0)
        self.assertIsNone(dry['fracao_mm_excluida_nos_completos'])
        self.save(33, [(24, .1)])
        wet = self.result(33)['selecao_v1']
        self.assertEqual(wet['excluidos']['chuva_12h'], 0)
        self.assertEqual(wet['excluidos']['soma_mm'], .1)
        self.assertEqual(wet['fracao_mm_excluida_nos_completos'], 1)

    def test_regions_partition_the_same_public_measurements(self):
        self.shift(0, 'scored', 5)
        self.shift(1, 'failed')
        self.shift(2, 'scored', 3)  # Nenhum local pode ser identificado neste turno.
        self.save(26, [(i, .2 if i == 1 else 0) for i in range(1, 25)])
        self.site = next(p for p in rain.panel() if p['region'] == 'Norte')
        self.save(27, [(i, 7 if i == 13 else 0) for i in range(1, 25)])
        report = self.result(39)
        regions = report['selecao_regional_v1']
        self.assertEqual(set(regions), set(cemaden.COUNTS))
        self.assertEqual(regions['Sudeste']['instrumentos'], 3)
        self.assertEqual(regions['Sudeste']['incluidos']['soma_mm'], .2)
        self.assertEqual(regions['Norte']['excluidos']['completos_com_hora_forte'], 1)
        self.assertEqual(regions['Norte']['fracao_mm_excluida_nos_completos'], 1)
        self.assertEqual(regions['Sudeste']['fracao_mm_excluida_nos_completos'], 0)
        self.assertEqual(regions['Sudeste']['casos_sem_classificacao'], 3)
        self.assertNotIn(self.site['point_id'], json.dumps(regions))
        for group in ('incluidos', 'excluidos'):
            for key, value in report['selecao_v1'][group].items():
                self.assertAlmostEqual(sum(r[group][key] or 0 for r in regions.values()), value)
        self.save(40, [(13, None)])
        north = self.result(40)['selecao_regional_v1']['Norte']
        self.assertIsNone(north['excluidos']['soma_mm'])
        self.assertIsNone(north['fracao_mm_excluida_nos_completos'])
        self.assertEqual(self.result(39), report)

    def test_region_without_sites_or_readings_is_not_dry(self):
        self.shift(0, 'failed')
        regions = self.result()['selecao_regional_v1']
        for name, count in [('Centro-Oeste', 0), ('Sul', 0), ('Nordeste', 1)]:
            with self.subTest(name=name):
                self.assertEqual(regions[name]['instrumentos'], count)
                self.assertEqual(regions[name]['excluidos']['casos'], count)
                self.assertIsNone(regions[name]['excluidos']['chuva_12h'])
                self.assertIsNone(regions[name]['excluidos']['soma_mm'])
                self.assertIsNone(regions[name]['fracao_mm_excluida_nos_completos'])

    def test_scored_group_requires_a_valid_check(self):
        self.shift(0, 'scored', 5, checked=sources.iso(T+20*H))
        with self.assertRaisesRegex(ValueError, 'fora da janela'):
            self.result(21)

    def test_future_and_tampering(self):
        with self.assertRaises(ValueError):
            self.result(401)
        path = self.save(14, [(1,1)])
        path.with_suffix('.jsonl.gz').write_bytes(b'corrompido')
        with self.assertRaises(ValueError):
            self.result()
