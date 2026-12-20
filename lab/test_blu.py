"""Leitura do mapa municipal em memória, sem consultas à Defesa Civil."""
from datetime import datetime, timedelta
import json
from unittest import TestCase

from . import blu, nowcast

RECEIVED = datetime(2026, 12, 20, 21, 53, tzinfo=nowcast.s.UTC)


def station(**changes):
    return dict(dict(tipo='alertablu', tipo_estacao='plv', estacao='Vorstadt',
                     estacao_id=87, regiao='Leste', horaLeitura='20/12/2026 - 18:45',
                     dados={'Variance': {'m15': 0., 'm30': .4, 'h01': .6}}), **changes)


def read(*rows, received=RECEIVED):
    return blu.parse(json.dumps(rows).encode(), received, nowcast.NEIGHBORHOODS)


class MapTests(TestCase):
    def test_local_end_native_fields_and_missing_duration(self):
        self.assertEqual(set(blu.STATIONS), set(nowcast.NEIGHBORHOODS))
        rows = read(station(), station(tipo='cemaden2'), station(tipo_estacao='lnm'))
        self.assertEqual(rows, {'Vorstadt': dict(end='2026-12-20T21:45:00Z',
                                                 mm={'15': 0., '30': .4, '60': .6})})
        partial = station(dados={'Variance': {'m15': None, 'm30': .4, 'h01': .6, 'm05': .2}})
        self.assertEqual(read(partial)['Vorstadt']['mm'], {'30': .4, '60': .6})
        self.assertFalse(read(station(dados={'Variance': dict(m15=None, m30=None, h01=None)})))

    def test_station_identity_network_and_region(self):
        for change in (dict(estacao_id=89), dict(estacao_id=87.), dict(tipo='cemaden2'),
                       dict(tipo_estacao='met'), dict(regiao='Oeste'), dict(estacao='Coripós')):
            with self.subTest(change=change):
                self.assertFalse(read(station(**change)))

    def test_age_and_local_clock(self):
        limit = RECEIVED.replace(hour=22, minute=0)
        self.assertTrue(read(station(), received=limit))
        self.assertFalse(read(station(), received=limit+timedelta(seconds=1)))
        self.assertTrue(read(station(horaLeitura='20/12/2026 - 18:40')))
        for stamp in ('20/12/2026 - 18:55', '20/12/2026 - 18:44', '20/12/2026 - 18:45:00',
                      '20/12/2026 18:45', '20/12/2026 - 18:35', None):
            with self.subTest(stamp=stamp):
                self.assertFalse(read(station(horaLeitura=stamp)))

    def test_bad_values_do_not_replace_a_missing_gauge_with_dry_weather(self):
        good = station(estacao='Glória', regiao='Sul', estacao_id=105)
        for value in (-.01, .8, '0', False, 501, float('nan'), float('inf')):
            with self.subTest(value=value):
                bad = station(dados={'Variance': dict(m15=value, m30=.4, h01=.6)})
                self.assertEqual(read(bad, good), read(good))
        for data in (None, {}, {'Variance': None}, {'Variance': dict(m15=.2, h01=.6)},
                     {'Variance': dict(m15=.2, m30=.4, h01=501)}):
            self.assertEqual(read(station(dados=data), good), read(good))

    def test_duplicates_and_invalid_structure(self):
        with self.assertRaises(ValueError):
            read(station(), station())
        for raw in (b'{}', b'[null]', b'[{"m15":0,"m15":1}]', b'['):
            with self.assertRaises(ValueError):
                blu.parse(raw, RECEIVED, nowcast.NEIGHBORHOODS)
