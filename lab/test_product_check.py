"""Testes offline. Nunca enviam consultas a provedores."""
import json
import tempfile
from datetime import timedelta
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from . import product_check as p

T = p.FIRST
H = p.HOUR
AT = T - 5*H
SITES = p.rain.IDS
KEY = 'teste local sem conta'


class Checks(TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.wn = self.enterContext(patch.object(p.rain, 'fetch_wn',
                                    return_value=dict.fromkeys(SITES, 0.5)))
        self.google = self.enterContext(patch.object(p.google_minutes,'daily',return_value={}))
        self.value = self.enterContext(patch.object(p.rain,'google_amount',return_value=1.0))
        self.obs = self.enterContext(patch.object(p.rain,'observations',
                                     return_value=dict.fromkeys(SITES, 1.0)))

    def plan(self, at=AT):
        return json.loads(p.plan(self.folder,at,'52').read_bytes())

    def test_reservations_and_end(self):
        for start in p.SHIFTS:
            for k in (6,5,4,3,2,1):
                item=p.plan(self.folder, start-k*H,'7')
                self.assertEqual(item is not None,k==6)
        self.assertEqual(len(list(self.folder.glob('*.json'))),60)
        self.assertFalse(p.plan(self.folder, T+720*H,'8'))
        self.assertFalse(p.plan(self.folder, T-timedelta(minutes=1),'9'))
        self.google.assert_not_called()

    def test_check_does_not_count(self):
        at = T-10*H
        row, token = p.issue(self.plan(at),KEY,lambda:at)
        self.assertEqual((row['state'],row['common'],row['n']),('readiness',5,0))
        self.assertIsNone(token)
        self.assertIsNone(p.plan(self.folder,at+H,'53'))
        self.assertTrue(p.plan(self.folder,AT,'54'))
        self.assertEqual(self.google.call_count,5)
        self.assertEqual(self.google.call_args.kwargs['days'],2)

    def test_two_sources_scorable_once_with_complete_measurements(self):
        row,token = p.issue(self.plan(),KEY,lambda:AT)
        self.assertEqual(row['common'],5)
        self.assertEqual(self.google.call_count,5)
        self.assertEqual(self.google.call_args.kwargs['days'],2)
        self.assertEqual(self.wn.call_count,1)
        self.assertNotIn(KEY,json.dumps(row))
        self.assertNotIn(SITES[0].encode(),token)
        self.assertEqual(p.close(row,token,KEY,lambda:T+13*H),row)
        self.obs.assert_not_called()
        scored = p.close(row,token,KEY,lambda:T+14*H)
        self.assertEqual(scored['n'],5)
        self.assertEqual(scored['scores']['google']['hit'],5)
        self.assertEqual(scored['scores']['wn3']['absolute'],2.5)
        self.assertEqual(scored['wins'],dict(google=5,wn3=0,ties=0))
        self.assertNotIn(SITES[0],json.dumps(scored))
        self.assertEqual(p.close(scored,token,KEY,lambda:T+15*H),scored)
        self.obs.assert_called_once()

    def test_partial_or_stale(self):
        row,token=p.issue(self.plan(),KEY,lambda:AT)
        self.assertEqual(p.close(row,token,KEY,lambda:AT+p.TTL)['state'],'expired')
        for data,key in [(b'bad',KEY),(token,'another'),(None,KEY)]:
            self.assertEqual(p.close(row,data,key,lambda:T+15*H)['state'],'missing')
        self.obs.assert_not_called()
        self.obs.return_value = {SITES[0]:0.}
        result=p.close(row,token,KEY,lambda:T+15*H)
        self.assertEqual(result['state'],'insufficient')
        self.assertNotIn('scores',result)
        timer = iter([T+14*H, AT+p.TTL])
        self.assertEqual(p.close(row,token,KEY,lambda:next(timer))['state'],'expired')

    def test_forecast_unavailable_never_treated_as_dry(self):
        self.value.return_value=None
        row,token=p.issue(self.plan(),KEY,lambda:AT)
        self.assertEqual((row['google'],row['common'],row['state']),(0,0,'failed'))
        self.assertIsNone(token)
        self.assertEqual(self.google.call_count,5)

    def test_no_key_no_spend_and_stale_forecast_blocked(self):
        plan=self.plan()
        for key,at in [('',AT),(KEY,T),(KEY,AT-H)]:
            self.assertEqual(p.issue(plan,key,lambda:at)[1],None)
        self.google.assert_not_called()
        self.wn.assert_not_called()
        timer=iter([AT]*6+[AT+timedelta(minutes=4)])
        self.assertIsNone(p.issue(plan,KEY,lambda:next(timer))[1])

    def test_same_intersection_all_decisions_and_bias(self):
        row = p.score(dict(a=.2,b=0.,c=.1,d=.2,e=5.),dict(a=.1,b=.2,c=.2,d=0.,f=5.),
                      dict(a=.19999999999999998,b=0.,c=.3,d=0.,e=5.,f=0.))
        self.assertEqual(row['n'],4)
        g,w = row['scores'].values()
        for k in ['hit','miss','false','dry']:
            self.assertEqual((g[k],w[k]),(1,1))
        self.assertAlmostEqual(g['bias'],0.)
        self.assertAlmostEqual(w['absolute'],.4)
        self.assertEqual(row['wins'],dict(google=2,wn3=2,ties=0))


class DayBoundary(TestCase):
    """Usar o seletor real e simular apenas as respostas da rede."""

    @patch.object(p.rain, 'fetch_wn', return_value=dict.fromkeys(SITES, 1.))
    @patch.object(p.google_minutes, '_request')
    def test_dawn_and_afternoon_use_one_page_per_site(self, request, wn):
        from .test_product_rain import daypart

        def reply(site, key, endpoint, params, failures):
            self.assertEqual(params['days'], params['pageSize'])
            return {'forecastDays': calendar[:params['days']]}

        request.side_effect = reply
        with tempfile.TemporaryDirectory() as directory:
            for i, count in [(0, 2), (1, 1)]:
                start = p.SHIFTS[i]
                at = start - 5*H
                first = T - 24*H if i == 0 else T
                calendar = [
                    dict(daytimeForecast=daypart(d, 1.),
                         nighttimeForecast=daypart(d + 12*H, 2.))
                    for d in (first, first + 24*H)
                ]
                if i == 0:
                    self.assertIsNone(p.rain.google_amount({'forecastDays':calendar[:1]},start))
                path = p.plan(Path(directory),at,'42')
                row, token = p.issue(json.loads(path.read_bytes()),KEY,lambda:at)
                self.assertEqual((row['state'], row['common']), ('waiting',5))
                self.assertIsNotNone(token)
                self.assertEqual(request.call_count,5)
                self.assertTrue(all(c.args[3]['days'] == count for c in request.call_args_list))
                request.reset_mock()
