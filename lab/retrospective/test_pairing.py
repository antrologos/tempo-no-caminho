"""Offline tests of WeatherNext amount verification and walk-forward calibration."""
import unittest
import numpy as np

from . import study as s
from .test_study import DATES, SITES, forecasts, sample


class PairedChecks(unittest.TestCase):
    def setUp(self):
        self.gfs=forecasts()
        self.wn=dict(init_time=DATES,rain_mm=np.ones((3,3,1)),p90_mm=np.full((3,3,1),2.))
        self.origin=int(DATES[0].astype(int))
        self.idx=DATES.astype(int)+24-self.origin
        self.y=np.full((3,self.idx.max()+1),np.nan)
        self.y[:,self.idx]=[1.,0.,6.]

    def test_exact_cycle_and_validity(self):
        self.gfs['rain_mm'][1,0,23]=np.nan
        self.y[1,self.idx[0]]=np.nan
        self.wn['rain_mm'][1,1,0]=np.nan
        self.wn['p90_mm'][2,0,0]=np.nan
        self.wn['init_time']=DATES.copy()
        self.wn['init_time'][0]+=np.timedelta64(1,'h')
        self.y[:,self.idx[0]+1]=2.
        r=s.compare_wn3(self.origin,self.y,self.wn,self.gfs)
        self.assertEqual(r['all_wn3']['n'],8)
        self.assertEqual(r['p90'],dict(n=8,above=2))
        pairs=r['paired']
        self.assertEqual((pairs['runs'],pairs['n']),(2,4))
        self.assertEqual(pairs['wn3']['mae'],4.)
        self.assertEqual(pairs['gfs']['mae'],4.5)
        self.assertEqual(pairs['wn3']['events']['6.0']['misses'],3)
        self.assertEqual(pairs['wn3']['events']['0.2']['false'],1)

    def test_rolling_uses_only_prior_training(self):
        p=s.aligned(SITES,self.origin,self.y,self.gfs)
        r=s.rolling_wn3(p,self.wn)
        self.assertEqual(r['folds'],1)
        self.assertEqual(r['events']['0.2']['spatial']['gfs']['n'],1)
        self.assertEqual(r['events']['0.2']['temporal']['gfs_wn3']['n'],2)
        # Changing observations at a held site during both training rounds cannot alter predictions.
        self.y[2,self.idx[:2]]=50.
        self.assertEqual(r,s.rolling_wn3(s.aligned(SITES,self.origin,self.y,self.gfs),self.wn))
        self.wn['rain_mm'][0]=np.nan
        self.assertEqual(s.rolling_wn3(p,self.wn)['status'],'insufficient')

    def test_threshold_changes_counts_only(self):
        y=np.array([True,False])
        prob=np.array([.025,.015])
        a=s.score(y,prob)
        b=s.score(y,prob,.02)
        self.assertEqual((a['misses'],b['hits'],b['false']),(1,1,0))
        self.assertEqual(a['brier'],b['brier'])

    def test_previous_years_are_additive_only(self):
        p=sample()
        previous=s.select(p,p['end']<s.SHORT_START)
        previous['end']-=365*24
        previous['run']-=52
        previous['month']-=12
        before,models=s.evaluate(p)
        after,extra=s.evaluate({k:np.concatenate((previous[k],p[k])) for k in p})
        self.assertEqual(before['train'],after['train'])
        self.assertEqual(after['historical_train'],before['train']+8)
        for level in models:
            self.assertEqual(models[level]['regional24'],extra[level]['regional24'])
            self.assertIn('historical',extra[level])
