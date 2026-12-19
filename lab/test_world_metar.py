"""Arquivos sintéticos NOAA/AWC, sem consultas à rede."""
import csv
from datetime import timedelta
import gzip
import io
import json
from unittest import TestCase

from . import visibility as v
from . import world_metar as w
from .test_visibility import NOW, SITE, row


def sample(*args, **kwargs):
    return {'temp_c': '23.1', 'wind_speed_kt': '7', 'wind_gust_kt': '18', **row(*args, **kwargs)}


def snapshot(*rows, sites=(SITE,), omit=()):
    fields = v.FIELDS.union({'temp_c', 'wind_speed_kt', 'wind_gust_kt'}).difference(omit)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, sorted(fields))
    writer.writeheader()
    writer.writerows(rows)
    data = {v.STATIONS: gzip.compress(json.dumps(sites).encode()),
            v.REPORTS: gzip.compress(buf.getvalue().encode())}
    calls = []

    def fetch(url):
        calls.append(url)
        return data[url], v.s.digest(data[url]), NOW

    result = w.snapshot(fetch)
    return result, calls, data


def read(*rows):
    return snapshot(*rows)[0][1]


class WorldMetarTest(TestCase):
    def test_global_cache_catalogue_and_provenance(self):
        extra = dict(SITE, icaoId='K1AB', country='US', lat=30, lon=-98, elev=120)
        inactive = dict(SITE, icaoId='SLLP', country='BO', lat=-16.52, lon=-68.18, elev=4061)
        us = sample(station_id='K1AB', latitude='30', longitude='-98', elevation_m='120',
                    raw_text='SPECI K1AB 190900Z AUTO 00000KT M1/4SM FG 00/00 A3000',
                    metar_type='SPECI', temp_c='0', wind_speed_kt='0')
        (stations, readings, provenance), calls, data = snapshot(
            sample(), us, us, sites=(extra, SITE, inactive))
        self.assertEqual(calls, [v.STATIONS, v.REPORTS])
        self.assertEqual(stations['SLLP'], (-16.52, -68.18, 4061, 'BO'))
        stamp = int((NOW - timedelta(minutes=12)).timestamp())
        self.assertEqual(readings, {'SBCT': [stamp, 23.1, 12.96, True], 'K1AB': [stamp, 0, 0, True]})
        self.assertIs(type(readings['SBCT'][0]), int)
        self.assertEqual(provenance, {'generated_at': v.s.iso(NOW), 'sha256': {
            'catalogue': v.s.digest(data[v.STATIONS]), 'metars': v.s.digest(data[v.REPORTS])}})
        self.assertNotIn('SPECI', json.dumps(readings))

    def test_knots_even_for_metric_reports_and_no_gust_substitution(self):
        metric = sample(raw_text='METAR SBCT 190900Z 14004MPS 9999 M01/M03 Q1010',
                        temp_c='-1', wind_speed_kt='8', wind_gust_kt='35')
        self.assertEqual(read(metric)['SBCT'][1:], [-1, 14.82, False])
        self.assertEqual(read(dict(metric, wind_speed_kt=''))['SBCT'][1:], [-1, None, False])

    def test_strict_visibility_and_one_sided_limits(self):
        for group, expected in [('0000', True), ('0900NDV', True), ('1000 FG', False),
                                ('9999', False), ('CAVOK', False), ('M1/4SM', True),
                                ('P6SM', False), ('1/2SM', True), ('5/8SM', False),
                                ('M1SM', None), ('P1/2SM', None), ('1/0SM', None),
                                ('//// RMK 02004KT 0000', None)]:
            with self.subTest(group=group):
                self.assertIs(read(sample(group))['SBCT'][3], expected)

    def test_independent_quality_and_non_finite_values(self):
        for invalid in ('-96', '61', 'nan', 'inf', '', 'null'):
            self.assertEqual(read(sample(temp_c=invalid))['SBCT'][1:], [None, 12.96, True])
        for invalid in ('-1', '244', 'nan', 'inf', '', 'VRB'):
            self.assertEqual(read(sample(wind_speed_kt=invalid))['SBCT'][1:], [23.1, None, True])
        self.assertEqual(read(sample('////', temp_c='-80', wind_speed_kt='0'))['SBCT'][1:],
                         [-80, 0, None])
        self.assertEqual(read(sample(temp_c='', wind_speed_kt=''))['SBCT'][1:], [None, None, True])
        no_wind = sample(raw_text='METAR SBCT 190900Z AUTO /////KT 0800 23/22 Q1011', wind_speed_kt='')
        self.assertEqual(read(no_wind)['SBCT'][1:], [23.1, None, True])
        self.assertEqual(read(sample('////', temp_c='', wind_speed_kt='')), {})

    def test_clock_metadata_and_station_flags(self):
        self.assertIn('SBCT', read(sample(age=60)))
        offset = sample(observation_time='2026-12-19T06:00:00-03:00')
        self.assertEqual(read(offset), read(sample()))
        for bad in (sample(age=61), sample(age=-1), sample(no_signal='TRUE'),
                    sample(maintenance_indicator_on='TRUE'), sample(latitude='nan'),
                    sample(longitude='-48'), sample(elevation_m='920'), sample(station_id='SBGR'),
                    sample(raw_text='METAR SBCT 190900Z NIL'), sample(raw_text='METAR SBGR 190900Z 03010KT 0600'),
                    sample(raw_text='METAR SBCT 190859Z 03010KT 0600'),
                    sample(observation_time='2026-12-19T09:00:20Z'),
                    sample(observation_time='2026-12-19T09:00:00'), sample(observation_time='bad')):
            with self.subTest(bad=bad):
                self.assertEqual(read(bad), {})

    def test_latest_and_corrected_do_not_mix_fields_or_resurrect_records(self):
        original = sample()
        corrected = sample('9999', corrected='TRUE', temp_c='', wind_speed_kt='5')
        recent = sample(age=2, temp_c='21')
        self.assertEqual(read(original, corrected, original)['SBCT'][1:], [None, 9.26, False])
        self.assertEqual(read(corrected, recent), read(recent))
        self.assertEqual(read(recent, corrected), read(recent))
        self.assertEqual(read(original, dict(corrected, no_signal='TRUE')), {})
        conflict = dict(original, temp_c='24')
        self.assertEqual(read(original, conflict, original), {})
        self.assertEqual(read(conflict, original), {})
        self.assertEqual(read(original, conflict, corrected), read(corrected))

    def test_changed_schema_or_duplicate_site(self):
        for field in ('temp_c', 'wind_speed_kt', 'corrected'):
            with self.assertRaises(ValueError):
                snapshot(omit=(field,))
        with self.assertRaises(ValueError):
            snapshot(sites=(SITE, SITE))
