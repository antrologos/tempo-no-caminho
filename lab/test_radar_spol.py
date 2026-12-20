"""Contrato do acervo e validação fora dos quadros de ajuste. Sem rede."""
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import radar_spol as spol

try:
    import numpy as np
except ImportError:
    np = None


class ArchiveTests(unittest.TestCase):
    def test_nominal_and_order(self):
        stamp = spol._timestamps(['0,2019-01-01_1255'], 2019)[0]
        self.assertEqual(stamp, datetime(2019, 1, 1, 12, 55))
        for line in ['0,2019-01-01_1300', '1,2018-01-01_1200', '1,2019-01-01_1255']:
            with self.assertRaises(ValueError):
                spol._timestamps(['0,2019-01-01_1255', line], 2019)

    def test_published_totals_match_years(self):
        path = Path(__file__).with_name('radar_spol_results.json')
        report = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(report['doi'], spol.DOI)
        self.assertFalse(report['usable_rate'])
        self.assertEqual(set(map(int, report['years'])), set(spol.FILES))
        self.assertEqual(spol.combine(report['years']), report['combined'])
        for year in report['years'].values():
            for lead in ('lead_15min', 'lead_30min'):
                result = year[lead]
                self.assertLessEqual(result['translated'], result['evaluated'])
                self.assertLessEqual(result['evaluated'], result['regular'])
                a, b = (result['scores'][key] for key in ('motion', 'persistence'))
                self.assertEqual(a['hits'] + a['misses'], b['hits'] + b['misses'])

    def test_checked_before_loading(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/'2019.csv'
            path.write_bytes(b'csv')
            spol._checked(path, sha256(b'csv').hexdigest())
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                spol._checked(path, spol.FILES[2019][0][1])


@unittest.skipUnless(np, 'O ensaio SPOL requer NumPy')
class MotionTests(unittest.TestCase):
    def setUp(self):
        self.stamps = [datetime(2019, 1, 1)+i*spol.STEP for i in range(4)]
        self.grid = np.zeros((4, 40, 40))
        for i, frame in enumerate(self.grid):
            frame[18-i:22-i, 14+2*i:18+2*i] = .75

    def test_future_held_out(self):
        report = spol.verify(self.stamps, self.grid)
        for key in ('lead_15min', 'lead_30min'):
            scores = report[key]['scores']
            self.assertEqual(scores['motion']['csi'], 1.)
            self.assertLess(scores['persistence']['csi'], 1.)
            self.assertIsNone(scores['delta_csi_day_bootstrap_95'])
        # Mudança de trajetória só no futuro. Nenhum reajuste permitido.
        self.grid[2] = self.grid[1]
        scores = spol.verify(self.stamps[:3], self.grid[:3])['lead_15min']['scores']
        self.assertLess(scores['motion']['csi'], 1.)
        self.assertEqual(scores['persistence']['csi'], 1.)

    def test_third_frame_cannot_change_30min_motion(self):
        expected = spol.verify(self.stamps, self.grid)['lead_30min']
        self.grid[2] = 0.
        self.assertEqual(spol.verify(self.stamps, self.grid)['lead_30min'], expected)

    def test_exact_cadence_and_qc(self):
        self.stamps[1] += timedelta(minutes=1)
        for key in ('lead_15min', 'lead_30min'):
            self.assertEqual(spol.verify(self.stamps, self.grid)[key]['regular'], 0)
        self.stamps[1] -= timedelta(minutes=1)
        for value in (np.nan, -1, 1.001):
            self.grid[0, 0, 0] = value
            report = spol.verify(self.stamps, self.grid)
            self.assertEqual(report['invalid_scans'], 1)
            self.assertEqual(report['lead_15min']['evaluated'], 1)
            self.assertEqual(report['lead_30min']['evaluated'], 0)

    def test_combined_csi_weights_cells(self):
        good = spol.verify(self.stamps, self.grid)
        self.grid[2] = self.grid[1]
        short = spol.verify(self.stamps[:3], self.grid[:3])
        combined = spol.combine({'a': good, 'b': short})
        self.assertEqual(combined['lead_15min']['evaluated'], 3)
        # 32 bons pixels + 6 coincidentes, 10 omissões e 10 falsos alarmes.
        self.assertAlmostEqual(combined['lead_15min']['motion']['csi'], 38/58, places=6)
        self.assertEqual(combined['lead_30min']['motion']['csi'], 1.)

    def test_empty_union_and_no_wrap(self):
        self.grid[:] = 0
        self.grid[1, :, -1] = 1
        result = spol.verify(self.stamps, self.grid)['lead_15min']
        self.assertEqual(result['translated'], 0)
        self.assertIsNone(result['scores']['motion']['csi'])
        self.assertEqual(result['evaluated'], 2)
