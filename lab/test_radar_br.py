"""Amostras sintéticas locais, sem consultar o CPTEC."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import radar_br as radar

try:
    import h5py
    import numpy as np
except ImportError:
    h5py = None


class ProbeTests(unittest.TestCase):
    def test_no_config_or_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(radar, 'urlopen') as web:
            self.assertEqual(radar.frames(datetime.now(timezone.utc), {'x': {}}), [])
            web.assert_not_called()
            with self.assertRaises(ValueError):
                radar.frames(datetime(2026, 12, 20), {})

    def test_index_never_reads_png_or_claims_rate(self):
        day = datetime(2026,12,20,tzinfo=timezone.utc)
        with patch.object(radar, '_download', side_effect=[OSError(), b'href="R12578316_202612201550.png"']) as read:
            out = radar.probe(day)
            self.assertEqual(read.call_count, 2)
            self.assertEqual(out['cangucu']['count'], 1)
            self.assertFalse(out['cangucu']['usable_rate'])
            self.assertIn('error', out['cptec'])

    def test_daily_catalog_monitor_ignores_new_png_and_preserves_last_good_index(self):
        day = datetime(2026, 12, 20, tzinfo=timezone.utc)
        sample = b'href="R13537460_202309272350.nc"'
        picture = b'href="R12578316_202612201550.png"'
        replies = [sample, picture, OSError(), picture.replace(b'1550', b'1610'),
                   sample+b' href="another.nc"', picture]
        with TemporaryDirectory() as folder, patch.object(radar, '_download', side_effect=replies) as read:
            path = Path(folder)/'radar.json'
            first = radar.watch(path, day)
            self.assertEqual(first['indices']['cptec']['numeric_candidates'], 1)
            self.assertEqual(first['indices']['cangucu']['numeric_candidates'], 0)
            self.assertEqual(radar.watch(path, day+timedelta(hours=20)), first)
            self.assertEqual(read.call_count, 2)
            second = radar.watch(path, day+timedelta(days=1))
            self.assertIn('error', second['indices']['cptec'])
            self.assertFalse(second['changed'])
            third = radar.watch(path, day+timedelta(days=2))
            self.assertEqual(third['changed'], ['cptec'])
            self.assertFalse(third['usable_rate'])
            self.assertEqual(read.call_count, 6)


@unittest.skipUnless(h5py, "Extensão opcional de radar requer numpy e h5py")
class RadarTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, RADAR_BR_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        self.now = datetime(2026,12,20,15,30,tzinfo=timezone.utc)
        self.sites = dict(a=dict(latitude=-22,longitude=-46), b=dict(latitude=5,longitude=0))
        self.rows = []
        for i in range(3):
            end = self.now - timedelta(minutes=25-10*i)
            name = str(i)+'.nc'
            with h5py.File(self.root/name, 'w') as f:
                f.attrs.update(source='RAD', time_coverage_start=(end-timedelta(minutes=1)).isoformat(),
                               time_coverage_end=end.isoformat())
                f.create_dataset('lat',data=[-22.018,-22.,-21.982]).attrs['units'] = 'degrees_north'
                f.create_dataset('lon',data=[-45.98,-46.,-46.02]).attrs['units'] = 'degrees_east'
                m = f.create_dataset('rainfall_rate', data=[[0,2,2],[4,10*i,6],[-99,8,10]])
                m.attrs.update(units='mm/h',standard_name='rainfall_rate',coordinates='lat lon',
                               _FillValue=-99,scale_factor=.1)
            self.rows.append(dict(file=name, received_at=(end+timedelta(minutes=1)).isoformat()))
        self.save()

    def save(self):
        for item in self.rows:
            item['sha256'] = sha256((self.root/item['file']).read_bytes()).hexdigest()
        (self.root/'frames.json').write_text(json.dumps(dict(source='RAD',files=self.rows)))

    def test_grid_orientation_zeros_gaps_and_scale(self):
        frames = radar.frames(self.now,self.sites)
        self.assertEqual([m['a'][50,50] for _,m in frames],[0.,1.,2.])
        t, m = frames[0]
        self.assertEqual(t, self.now-timedelta(minutes=25))
        self.assertNotIn('b',m)
        self.assertEqual(m['a'].shape,(101,101))
        self.assertAlmostEqual(m['a'][50,51], .4)
        self.assertAlmostEqual(m['a'][49,50], .8)
        self.assertTrue(np.isnan(m['a'][49,51]))
        self.assertTrue(np.isnan(m['a'][0,0]))

    def test_no_future_stale_or_skipped(self):
        for minutes in (-5,16):
            self.assertEqual(radar.frames(self.now+timedelta(minutes=minutes), self.sites),[])
        self.rows.reverse()
        self.save()
        self.assertEqual(radar.frames(self.now,self.sites),[])

    def test_reflectivity_is_never_a_rate(self):
        with h5py.File(self.root/'0.nc','r+') as f:
            f['rainfall_rate'].attrs['units'] = 'dBZ'
        with self.assertRaisesRegex(ValueError,'manifesto'):
            radar.frames(self.now,self.sites)
        self.save()
        with self.assertRaisesRegex(ValueError,'mm/h'):
            radar.frames(self.now,self.sites)

    def test_echo_motion_no_missing_to_zero(self):
        a = np.full((60,60),15.)
        a[18:38,20:33] = 40.
        b = np.roll(a,(1,-3),axis=(0,1))
        b[:3,:] = np.nan
        shift = radar._displacement(a,b,radius=5)
        self.assertEqual((shift['dx_columns'],shift['dy_rows']),(-3,1))
        self.assertEqual(shift['iou'],1.)
        self.assertIsNone(radar._displacement(a,np.full_like(b,np.nan),radius=5))
