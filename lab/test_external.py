"""Integração dos placares, inclusive ausência total de dados e separação entre alvos."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import external as ex, google_check, wn_verified
from .science.archive import utc


class ExternalTests(TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.data=self.root/'data'
        self.data.mkdir()
        self.now=utc('2026-12-20T16:55:00Z')

    def test_no_data_is_not_accuracy(self):
        with patch.object(google_check.google,'fetch',side_effect=AssertionError('rede')):
            r=ex.report(self.data,self.now,'no_key')
        self.assertFalse(r['publish_allowed'])
        self.assertEqual(r['wn3_history']['scores']['path']['mae'],None)
        self.assertEqual(r['wn3_verified']['blocks']['pending'],0)
        self.assertEqual(r['google_weather']['verified'],0)
        doc=ex.markdown(r)
        self.assertIn('Sem chave',doc)
        self.assertIn('sem taxa de acerto',doc)
        self.assertIn('WeatherNext 3',doc)
        self.assertIn('© 2024-6 Google LLC',doc)

    def test_decorate_once_and_refresh(self):
        for name in ex.REPORTS:
            (self.root/(name+'.md')).write_text('# Título\n\nRelatório original.\n')
        r=ex.report(self.data,self.now,'disabled')
        ex.include(self.root,r)
        r['google_weather']['status']='reserved'
        ex.include(self.root,r)
        ex.include(self.root,r)
        for name in ex.REPORTS:
            text=(self.root/(name+'.md')).read_text()
            self.assertEqual(text.count(ex.LINK),1)
            self.assertIn('Janela reservada',text)
            self.assertNotIn('suspensas',text)
            self.assertTrue(text.endswith('Relatório original.\n'))

    def test_coverage_and_routes_keep_their_own_cutoff(self):
        report = ex.report(self.data, self.now, 'disabled')
        ex.include(self.root, report)
        for name in ('coverage', 'routes'):
            with self.subTest(name=name):
                path = self.root / (name + '.md')
                self.assertFalse(path.exists())
                body = 'Corte local em 2026-12-20T15:00:00Z.\n\n## Resultados\n'
                path.write_text(f'# {name}\n\n{body}')
                ex.include(self.root, report)
                original = path.read_bytes()
                ex.include(self.root, report)
                self.assertEqual(path.read_bytes(), original)
                text = path.read_text()
                self.assertIn('Corte da comparação externa em 2026-12-20T16:55:00Z', text)
                self.assertIn('**Google Weather**', text)
                self.assertIn('**WeatherNext 3**', text)
                self.assertTrue(text.endswith(body))

    def test_damaged_bootstrap(self):
        target=self.root/'experiments/wn3-bootstrap-v1/receipt.json'
        target.parent.mkdir(parents=True)
        target.write_text('{}')
        with self.assertRaises(ValueError):
            wn_verified.report(self.data,self.now)

    def test_historical_volumes_respect_cutoff(self):
        r=ex.report(self.data,utc('2027-05-02T16:55:00Z'),'no_key')
        for k in ('wn3_history','wn3_verified'):
            self.assertEqual(utc(r[k]['as_of']),wn_verified.LOCK)
