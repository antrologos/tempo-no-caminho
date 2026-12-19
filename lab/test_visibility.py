"""Lotes sintéticos do mesmo formato CSV/gzip publicado pela NOAA/AWC."""
import csv
from datetime import datetime, timedelta
import gzip
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import visibility as v

NOW = datetime(2026, 12, 19, 9, 12, tzinfo=v.s.UTC)
SITE = dict(id='SBCT', icaoId='SBCT', country='BR', siteType=['METAR'],
            lat=-25.53, lon=-49.17, elev=914)
SITES = {'SBCT': (-25.53, -49.17, 914)}


def row(groups='0800 FG', age=12, **kw):
    t = NOW - timedelta(minutes=age)
    sample = dict.fromkeys(v.FIELDS, '')
    sample.update(station_id='SBCT', latitude='-25.53', longitude='-49.17', elevation_m='914',
                  metar_type='METAR', observation_time=v.s.iso(t),
                  raw_text=f'METAR SBCT {t:%d%H%M}Z AUTO 02007G18KT 350V050 {groups} 23/22 Q1011')
    sample.update(kw)
    return sample


def read(*samples):
    return v.parse(samples, SITES, NOW)[0]


def files(stations, rows):
    data = io.StringIO()
    w = csv.DictWriter(data, sorted(v.FIELDS))
    w.writeheader()
    w.writerows(rows)
    return {v.STATIONS:gzip.compress(json.dumps(stations).encode()),
            v.REPORTS:gzip.compress(data.getvalue().encode())}


class TestVisibility(TestCase):
    def test_measures_and_censoring(self):
        for token, metres, bound in [('0000 FZFG',0,'max'), ('9999',10000,'min'),
                                     ('CAVOK',10000,'min'), ('0700NDV',700,''), ('5000 BR',5000,'')]:
            r, = read(row(token))
            self.assertEqual((r['metres'], r['bound']), (metres, bound))
            self.assertEqual(r['mist'], token == '5000 BR')
        self.assertEqual(read(row('////'), row('CAVOK', age=61)), [])

    def test_fog_is_local_and_current(self):
        self.assertTrue(read(row())[0]['fog'])
        self.assertEqual(read(row('8000 MIFG NSC'))[0]['fog_type'], 'MIFG')
        for weather in ('9999 VCFG', '9999 RMK FG', '9999 TEMPO 0000 FG',
                        '9999 BECMG 1000 BR', '0400 +RA'):
            r, = read(row(weather))
            self.assertFalse(r['fog'] or r['mist'])
        self.assertFalse(read(row(present_weather_sensor_off='TRUE'))[0]['fog'])

    def test_reject_bad_place_clock_and_flags(self):
        self.assertEqual(len(read(row(age=60))),1)
        for bad in [row(age=61),row(age=-1),row(no_signal='TRUE'),row(maintenance_indicator_on='TRUE'),
                    row(observation_time='2026-12-19T09:00:00'), row(observation_time='not-a-time'),
                    row(latitude='nan'), row(longitude='-48'), row(elevation_m='700'), row(station_id='SBGR'),
                    row(raw_text='METAR SBCT 190900Z NIL'), row(raw_text='METAR SBGR 190900Z 03010KT 0600 FG'),
                    row(raw_text='METAR SBCT 190859Z 03010KT 0600 FG')]:
            self.assertEqual(read(bad), [])

    def test_prefer_newer_speci_and_corrections(self):
        special = row(metar_type='SPECI', age=1, raw_text='SPECI SBCT 190911Z VRB03KT 0200 FG')
        self.assertEqual(read(row(),special,row())[0]['metres'],200)
        self.assertEqual(read(row(),row('9999',corrected='TRUE'))[0]['metres'],10000)
        self.assertEqual(read(row(),row('9999')),[])
        self.assertEqual(read(row(),row('////',corrected='TRUE')),[])
        self.assertEqual(read(row(),dict(special, no_signal='TRUE')),[])

    def test_snapshot_preserves_national_subset(self):
        payloads = files([SITE,dict(SITE,icaoId='SAEZ',country='AR'),dict(SITE,icaoId='SBGR',elev=None)],
                         [row(),row(station_id='SAEZ'),row(station_id='SBGR')])
        calls = []
        def fetch(url):
            calls.append(url)
            data = payloads[url]
            return data, v.s.digest(data), NOW
        snap = v.snapshot(fetch)
        self.assertEqual(calls, [v.STATIONS,v.REPORTS])
        self.assertEqual(snap['counts']['catalogue'], 2)
        self.assertEqual(snap['counts']['used'], 1)
        self.assertNotIn('Q1011', json.dumps(snap))
        self.assertEqual(snap['source'], 'NOAA-AWC')
        self.assertEqual(snap['generated_at'], '2026-12-19T09:12:00Z')

    def test_no_duplicate_sites_or_unrecognised_schema(self):
        with self.assertRaises(ValueError):
            v.catalogue(files([SITE,SITE],[])[v.STATIONS])
        payloads = files([SITE],[])
        payloads[v.REPORTS] = gzip.compress(b'raw_text,station_id\n')
        with self.assertRaises(ValueError):
            v.snapshot(lambda url:(payloads[url],'test',NOW))

    def test_failed_update_does_not_keep_old_snapshot(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/'visibility.json'
            out.write_text('stale')
            with patch('sys.argv', ['visibility', '--output', str(out)]), patch.object(v, 'snapshot', side_effect=OSError):
                with self.assertRaises(SystemExit):
                    v.main()
            doc = json.loads(out.read_bytes())
            self.assertEqual(doc['stations'], [])
            self.assertEqual(doc['error'], 'OSError')

    def test_miles_and_one_sided_limits(self):
        for token, observations in [('1 1/2SM', (2414,'')), ('1/2SM', (805,'')),
                                    ('M1/4SM', (403,'below')), ('P6SM', (9656,'above')),
                                    ('10SM', (16093,'atleast')), ('15SM', (24140,''))]:
            r, = read(row(token))
            self.assertEqual((r['metres'],r['bound']),observations)
        for token in ('M1/0SM', '1/1SM', '////SM', '0SM', '6 1SM', '99SM', 'M1 1/2SM', '1SMKM'):
            self.assertEqual(read(row(token)),[])

    def test_global_catalogue_tuples_and_duplicate_guard(self):
        site = dict(SITE, icaoId='K1AB', country='US', lat=37.5, lon=-120.9, elev=25)
        news = row(raw_text='SPECI K1AB 190900Z AUTO 00000KT M1/4SM FG VV000 04/04 A3018 RMK AO2',
                   station_id='K1AB', metar_type='SPECI', latitude='37.5', longitude='-120.9',
                   elevation_m='25')
        payloads = files([SITE,site,dict(site,icaoId='CXXX',country=None),
                          dict(site,icaoId='CYYY',country='CA',elev=9999)], [row(),news,news])
        snap = v.snapshot(lambda url:(payloads[url], 'test', NOW))
        self.assertEqual(snap['counts']['used'], 2)
        self.assertEqual(snap['counts']['countries'], 2)
        self.assertEqual(len(snap['stations']), 1)
        self.assertEqual(snap['international'], [['K1AB','US',37.5,-120.9,25.0,
                         int((NOW-timedelta(minutes=12)).timestamp()),'SPECI',403,'below','FG',False]])
        self.assertNotIn('A3018', json.dumps(snap))

    def test_global_sites_at_altitude(self):
        good = dict(SITE, icaoId='SLLP', country='BO', lat=-16.52, lon=-68.18, elev=4061)
        bad = [dict(good, icaoId='ZZZ1', lat=-99.9), dict(good, icaoId='ZZZ2', lon=181),
               dict(good, icaoId='ZZZ3', country='BR', lat=9)]
        self.assertEqual(set(v.catalogue(files([good,*bad],[])[v.STATIONS])), {'SLLP'})
