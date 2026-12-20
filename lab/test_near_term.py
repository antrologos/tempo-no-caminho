"""Verificação do isolamento, cronologia e pares no ensaio de curto prazo."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from . import near_term as n, goes_rain

NOW=n.utc('2026-12-21T11:30:00Z')
FIRST=n.utc('2026-12-21T12:00:00Z')
SITE=next(iter(n.sh.SITES))


class NearTerm(TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.curve=self.root/'curves'/'2026-12-21.json.gz'
        self.sig=n.sh.seal(self.curve,{'cutoff':n.s.iso(NOW-n.HOUR)})
        self.fit=patch.object(n,'load_models',return_value=({}, {}, self.sig))
        self.fit.start()
        self.addCleanup(self.fit.stop)

    def emit(self,now=NOW,end=None):
        with patch.object(n,'inputs',return_value=[]):
            return n.issue(self.root,self.root,now,lambda:end or now,None)

    def test_only_one_issue_and_no_double_count(self):
        self.assertEqual(self.emit(),'issued')
        self.assertEqual(self.emit(),'already_issued')
        self.assertEqual(self.emit(NOW+n.HOUR),'issued')
        rows,events=n.issued(self.root,NOW,FIRST+3*n.HOUR)
        self.assertEqual(len(events),2)
        self.assertEqual(len(rows),3*len(n.sh.SITES))
        self.assertTrue(all(r['image'] is None and not r['pred'] for r in rows.values()))

    def test_pending_before_end(self):
        self.emit()
        r=n.report(self.root,self.root,FIRST+n.HOUR)
        self.assertEqual(r['pending'],len(n.sh.SITES)*2)
        self.assertFalse(r['publish_allowed'])
        self.assertIn('Aguardando pares',n.markdown(r))

    def test_no_late_or_reserved_issuance(self):
        self.assertEqual(self.emit(end=FIRST),'missed_deadline')
        self.assertEqual(self.emit(FIRST-n.MARGIN/2),'outside_window')
        self.assertEqual(self.emit(n.sh.LOCK-n.MARGIN*2),'outside_window')
        self.assertFalse((self.root/'issues').exists())

    def test_reject_changed_curve(self):
        self.emit()
        self.curve.unlink()
        n.sh.seal(self.curve,{'cutoff':n.s.iso(NOW+n.HOUR)})
        with self.assertRaises(ValueError):
            n.issued(self.root,NOW,FIRST+n.HOUR)

    def test_old_capture_and_failure_never_become_zero(self):
        frames=[(NOW-i*n.HOUR,{}) for i in (3,2,1)]
        self.assertEqual(n.motion(frames,NOW,FIRST),('stale_or_missing',{}))
        def down(*args):
            raise goes_rain.Unavailable()
        self.assertEqual(n.satellite(NOW,FIRST,down),({'status':'unavailable'},{}))

    def test_scores_exclude_missing_and_compare_identical_pairs(self):
        def case(mm,p):
            return dict(image=None,pred=dict(rain=dict(original=.3,iso=p,bayes=.5,logistic=.25))),mm
        sample=[case(None,.6),case(2,None),case(0,.2),case(.2,.9)]
        score=n.evaluate(sample)['rain']
        self.assertEqual((score['available'],score['common'],score['events']),(3,2,1))
        self.assertEqual(score['scores']['iso']['hits'],1)
        self.assertEqual(score['scores']['original']['false_alarms'],1)
        self.assertEqual(score['scores']['logistic']['misses'],1)
        self.assertEqual(n.movement(sample)['common'],0)

    def test_motion_matches_only_comparable_volumes(self):
        a=dict(image=dict(status='ok',mm=6.,persistence_mm=.1),caminho=0.,ponto=.1)
        b=dict(a,ponto=None)
        d=n.movement([(a,6.),(a,None),(b,1.)])
        self.assertEqual((d['available'],d['common']),(3,1))
        self.assertEqual(d['scores']['motion']['heavy']['hits'],1)
        self.assertEqual(d['scores']['persistence']['heavy']['misses'],1)

    def test_no_probability_crossings(self):
        with patch.object(n.sh.methods,'predict',side_effect=lambda m,x:dict(bayes=m,logistic=m)), \
             patch.object(n.isotonic,'predict',side_effect=lambda m,p:m):
            fitted=dict(rain=.1,heavy=.9)
            preds=n.alternatives({k:{'p':v} for k,v in fitted.items()},fitted,fitted)
        self.assertEqual(preds['heavy'],dict(original=.9,bayes=.1,logistic=.1,iso=.1))

    def test_model_lead_is_from_the_origin_not_time_of_reuse(self):
        decision=NOW-8*n.HOUR
        meta={'generated_at':n.s.iso(decision),'decision_at':n.s.iso(decision),'input':'abc','release':'r'}
        end=FIRST+n.HOUR
        row={'app':{'median':0,'pop':.5,'p6':0},'point':SITE,'region':n.sh.SITES[SITE]['region'],'end':n.s.iso(end),'rain':{},'heavy':{}}
        with patch.object(n,'batches',return_value=({'forecasts':[(decision,None,{'sha256':'abc'})]},{})), \
             patch.object(n.sh.ex,'selected',return_value=[(meta,row,end,{})]), \
             patch.object(n.ps,'provider',return_value={}):
            _,v=next(n.inputs(self.root,NOW,FIRST))
            self.assertEqual(v['xs']['rain']['lead'],'6-18h')
