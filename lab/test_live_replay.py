"""Executar as decisões de produção com entradas sintéticas. Sem rede."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import live_replay as rr
from .science.archive import CORE

MIN = 60_000
AT = 4*60*MIN


def point(mm, code, decision, at=AT):
    fields={key:dict(weather_code=code, mm=mm) for key in (*CORE,'best_match')}
    return dict(at=at, decision=decision, core=fields, ens={})


class ReplayTests(TestCase):
    def test_gaps_not_dry(self):
        out=rr.simulate([point(None,None,0),point(0,0,0)],[])
        self.assertEqual(out['frames'],[dict(heavy=None,level=None),dict(heavy=False,level=0)])
        self.assertEqual(rr.grade([(None,True),(True,None),(False,False)])["n"],1)

    def test_no_retroactive_refresh_and_one_tone(self):
        path = [dict(at=AT-60*MIN,ids=[]),dict(at=AT, ids=[0,1,2])]
        frames=[point(0,0,0),point(9,65,AT-29*MIN),point(0,0,AT+MIN)]
        out=rr.simulate(frames,[path])
        self.assertEqual(out["frames"][1],dict(heavy=True,level=3))
        r=out["trips"][0]["stops"][-1]
        self.assertEqual((r["departure"],r["arrival"],r["changed"]),(0,3,1))
        self.assertEqual((r["visual"],r["audio"],r["tones"]),(20,20,1))
        self.assertEqual(out["trips"][0]["total"],1)

    def test_withdrawal_and_incomplete_observation(self):
        path=[dict(at=AT-60*MIN,ids=[]),dict(at=AT,ids=[0,1])]
        frames=[point(10,65,0),point(0,0,AT-21*MIN)]
        r=rr.simulate(frames,[path])["trips"][0]["stops"][-1]
        self.assertEqual((r["visual"],r["audio"],r["withdrawn"]),(60,30,True))
        issues=rr.passages([dict(r,mm=0,complete=True),dict(r,mm=None,complete=True),
                            dict(r,mm=4,complete=False)])
        self.assertEqual(issues['paired'],1)
        self.assertEqual(issues['visual']['false_alarms'],1)
        self.assertEqual(issues['final']['correct_negatives'],1)
        self.assertEqual(issues['withdrawn'],1)

    def test_indirect_code_vs_hourly_amount_and_thunder(self):
        coded=point(.1,0,0)
        coded['core'][CORE[0]]['weather_code']=65
        coded['core']['best_match']['weather_code']=82
        path=[dict(at=AT,ids=[0])]
        out=rr.simulate([coded],[path])
        self.assertEqual(out['frames'][0],dict(heavy=True,level=3))
        r=out['trips'][0]['stops'][0]
        self.assertEqual((r['visual'],r['audio'],r['tones']),(0,None,0))
        case=rr.simulate([point(.1,95,0)],[path])['trips'][0]
        self.assertEqual(case['total'],1)
        self.assertEqual(case['stops'][0]['thunder'],0)
        self.assertIsNone(case['stops'][0]['visual'])
        self.assertEqual(case['stops'][0]['tones'],0)

    def test_empty_and_no_relabel_after_lock(self):
        with TemporaryDirectory() as d:
            z=rr.evaluate(Path(d)/'data',rr.LOCK+rr.HOUR)
        self.assertEqual(z['until'],rr.s.iso(rr.LOCK))
        self.assertEqual(z['stations']['path']['n'],0)
        self.assertEqual(z['simulated']['paired'],0)
        self.assertIn('sem mediana',rr.markdown(z))
        for r in z['synthetic']:
            self.assertGreater(r['advanced'],0)
            self.assertLessEqual(r['advanced'],r['audible'])
            self.assertLessEqual(r['audible'],r['with_refresh'])
