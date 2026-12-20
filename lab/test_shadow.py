"""Testes temporais de ponta a ponta com os mesmos formatos do arquivo público."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect, operational as op, shadow as sh, sources as s

H = collect.HOUR
ORIGIN = sh.FIRST + 2*H
TARGET = ORIGIN + 5*H
POINT = 'IN81609'


class FlowTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.root = root
        self.data = root/'data'
        self.folder = root/'trials'/sh.audit.PROTOCOL

    def forecast(self, decision, end=TARGET, p=.68, *, lag=5):
        def row(name, values):
            return dict(point_id=POINT, model=name, source='open-meteo', kind='forecast',
                        interval_start=s.iso(end-H), valid_at=s.iso(end), duration_minutes=60,
                        retrieved_at=s.iso(decision), quality='ok', values=values)
        rows = [row(k,dict(precipitation_mm=.14,provider_probability=p)) for k in op.MODELS]
        for family in op.ENSEMBLES:
            rows.append(row(family,dict(members_mm=[.14]*op.MEMBERS[family[9:]][1])))
        info=collect.save(self.data/decision.strftime('forecasts-%Y%m%d%H.json'), 'forecasts',
                          rows,[],[],decision,panel=s.STATIONS)
        at=decision+lag*H/60
        batch=(decision,self.data/decision.strftime('forecasts-%Y%m%d%H.jsonl.gz'),info)
        op.snapshot(batch,self.root/'benchmarks',s.STATIONS.name, sh.SITES,
                    dict(engine='fixed',release='test'),lambda: at,sh.Counter())
        return info['sha256']

    def observe(self, end, mm, when):
        row = dict(point_id=POINT,source='INMET',model='automatic',kind='observation',
                   interval_start=s.iso(end-H),valid_at=s.iso(end),duration_minutes=60,
                   station_id='81609',distance_km=0,elevation_delta_m=0,
                   quality='ok',retrieved_at=s.iso(when),values=dict(precipitation_mm=mm))
        collect.save(self.data/when.strftime('inmet-%Y%m%d%H.json'),'inmet',[row],[],[],when,panel=s.STATIONS)

    def generate(self):
        self.forecast(sh.FIRST-10*H,sh.FIRST-6*H)
        self.observe(sh.FIRST-6*H,.14,sh.FIRST-4*H)
        self.forecast(ORIGIN)
        self.observe(TARGET,9,TARGET+H)

    def result(self,at=ORIGIN+H/4,freeze=True):
        return sh.run(self.data,self.root/'reports',freeze=freeze,clock=lambda:at)

    def test_candidates_frozen_before_labels_and_read_once(self):
        self.generate()
        first=self.result()
        self.assertEqual(first['new_predictions'],1)
        self.assertEqual(first['unique_pending'],1)
        self.assertFalse(first['publish_allowed'])
        self.assertEqual(first['training']['tasks']['rain']['events'],0)
        self.assertEqual(first['training']['tasks']['point']['events'],1)
        self.assertEqual(first['evaluations']['rain']['support']['n'],0)
        f,=self.folder.glob('forecasts/*/*.gz')
        frozen=f.read_bytes()
        item=sh.unseal(f)[0]['rows'][0]['tasks']
        self.assertEqual(item['point']['preds']['equal'],1.)
        self.assertEqual(item['rain']['preds']['equal'],0.)
        self.assertNotIn('y',item['heavy']['x'])
        for method in sh.audit.CANDIDATES:
            self.assertLessEqual(item['heavy']['preds'][method],item['rain']['preds'][method])
        with patch.object(sh.methods,'fit',side_effect=AssertionError('reajuste indevido')):
            self.assertEqual(self.result()['new_predictions'],0)
            before=self.result(TARGET+H,False)
            self.assertEqual(before['gaps']['observations'],1)
            after=self.result(TARGET+2*H,False)
            self.assertEqual(after['evaluations']['heavy']['support']['events'],1)
        self.assertEqual(f.read_bytes(),frozen)

    def test_no_hindsight_or_duplicate_overlap(self):
        self.generate()
        self.result()
        self.forecast(ORIGIN+H,p=.15)
        self.result(ORIGIN+H+H/4)
        self.assertEqual(len(list(self.folder.glob('forecasts/*/*.gz'))),2)
        a=self.result(TARGET+2*H,False)
        group=a['evaluations']['point']
        self.assertEqual(group['support']['n'],1)
        self.assertEqual(group['candidates']['bayes']['comparisons']['app']['misses_ref'],1)
        self.assertEqual(a['training']['tasks']['point']['rows'],1)

    def test_cannot_reissue_after_hour_or_with_late_inputs(self):
        self.forecast(ORIGIN,lag=31)
        self.assertEqual(self.result(ORIGIN+H)['new_predictions'],0)
        self.forecast(ORIGIN+H)
        self.assertEqual(self.result(TARGET-H-H/4)['new_predictions'],0)
        self.assertEqual(self.result(TARGET+H)['new_predictions'],0)

    def test_incomplete_forecasts_and_gaps_are_not_dry(self):
        self.forecast(ORIGIN,p=None)
        result=self.result()
        self.assertEqual(result['training']['tasks']['rain']['rows'],0)
        self.observe(TARGET,0,TARGET+H)
        result=self.result(TARGET+2*H,False)
        self.assertEqual(result['gaps']['point'],1)
        self.assertEqual(result['evaluations']['point']['support']['n'],0)
        self.assertEqual(result['evaluations']['rain']['support']['n'],1)
        self.assertEqual(result['evaluations']['rain']['candidates']['bayes']['n'],0)

    def test_forecast_damage_and_modified_protocol_block_review(self):
        self.generate()
        self.result()
        f,=self.folder.glob('forecasts/*/*.gz')
        f.write_bytes(f.read_bytes()[:-10])
        with self.assertRaises((EOFError,OSError,ValueError)):
            self.result(TARGET+2*H,False)
        (self.folder/'protocol.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'Protocolo'):
            self.result()

    def test_reserve_locked_and_score_sealed_even_with_a_late_job(self):
        start=sh.LOCK+2*H
        end=start+6*H
        self.forecast(start,end)
        self.observe(end,11,end+H)
        self.result(start+H)
        result=self.result(start+2*sh.DAY,False)
        self.assertEqual(result['training']['cutoff'],s.iso(sh.LOCK))
        self.assertEqual(result['evaluations']['rain']['confirmation']['status'],'locked')
        self.assertEqual(result['evaluations']['rain']['support']['n'],0)
        before=self.result(sh.FINAL+sh.DAY)
        self.assertEqual(before['through_exclusive'],s.iso(sh.FINAL))
        self.assertEqual(before['evaluations']['rain']['confirmation']['support']['events'],1)
        self.assertFalse(before['publish_allowed'])
        self.observe(end,0,sh.FINAL+2*sh.DAY)
        with patch.object(sh,'score',side_effect=AssertionError('nova consulta após encerramento')):
            after=self.result(sh.FINAL+3*sh.DAY)
        self.assertEqual(after['evaluations'],before['evaluations'])

    def test_cannot_unlock_by_requesting_a_future_as_of(self):
        from contextlib import redirect_stderr
        from io import StringIO
        buf=StringIO()
        with patch('sys.argv', ['shadow','--data',str(self.data),'--output',str(self.root),
                                '--as-of',s.iso(sh.FINAL)]), patch.object(s,'now',return_value=ORIGIN), redirect_stderr(buf):
            with self.assertRaises(SystemExit):
                sh.main()
        self.assertIn('futura',buf.getvalue())

    def test_exploration_cached_before_final(self):
        self.generate()
        self.result()
        locked=self.result(sh.LOCK+9*sh.DAY)
        self.assertEqual(locked['through_exclusive'],s.iso(sh.LOCK+7*sh.DAY))
        with patch.object(sh,'score',side_effect=AssertionError('leitura repetida')):
            still=self.result(sh.LOCK+11*sh.DAY)
        self.assertEqual(still['evaluations'],locked['evaluations'])
        self.assertEqual(still['evaluations']['point']['confirmation']['status'],'locked')

    def test_candidate_horizon_uses_availability_not_old_input(self):
        self.forecast(ORIGIN,end=ORIGIN+11*H)
        self.result(ORIGIN+7*H)
        f,=self.folder.glob('forecasts/*/*.gz')
        self.assertEqual(sh.unseal(f)[0]['rows'][0]['tasks']['rain']['x']['lead'],'0-6h')
