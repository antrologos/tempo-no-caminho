"""Testes offline. Nunca enviam consultas a provedores."""
import json
import os
import re
import subprocess
import tempfile
from contextlib import redirect_stdout
from datetime import timedelta
from io import StringIO
from pathlib import Path
from textwrap import dedent
from unittest import TestCase
from unittest.mock import patch

from . import collect, product_check as p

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

    def test_no_reservation_at_the_exclusive_deadline(self):
        for t in p.SHIFTS:
            self.assertIsNone(p.plan(self.folder, t-p.MARGIN, '52'))
            self.assertIsNone(p.plan(self.folder, t-p.MARGIN+timedelta(seconds=1), '52'))
            self.assertIsNotNone(p.plan(self.folder, t-p.MARGIN-timedelta(seconds=1), '52'))
        self.assertEqual(len(list(self.folder.glob('*.json'))), 60)

    def test_symmetric_schedule_preserves_the_request_budget(self):
        workflow = Path(__file__).resolve().parents[1]/'.github/workflows/produtos.yml'
        cron = re.findall(r"- cron: '([0-9]+) ([0-9,]+) [*] [*] [*]'", workflow.read_text())
        times = sorted(60*int(h)+int(m) for m, hours in cron for h in hours.split(','))
        self.assertEqual(len(times), 8)
        self.assertEqual(times[4:], [t+720 for t in times[:4]])
        midnight = T.replace(hour=0)
        for shift in p.SHIFTS[:2]:
            # Mesmo na janela mínima de 2 h, a segunda execução cabe com folga.
            attempts = [midnight+timedelta(minutes=t) for t in times]
            eligible = [t for t in attempts if shift-7*H <= t < shift-p.MARGIN]
            self.assertEqual(len(eligible), 2)
            self.assertEqual(eligible[0], shift-6*H+timedelta(minutes=13))
            self.assertGreaterEqual(shift-p.MARGIN-eligible[-1], timedelta(hours=2))
            self.assertGreaterEqual(eligible[1]-eligible[0], timedelta(minutes=120))
            checks = [t+24*H for t in attempts
                      if shift+p.LAG <= t+24*H < shift-7*H+p.TTL]
            self.assertEqual(len(checks), 2)
            self.assertGreaterEqual(checks[1]-checks[0], H)
            self.assertLess(checks[1]+timedelta(minutes=9), shift-7*H+p.TTL)
            self.assertLess(eligible[1]+timedelta(minutes=147)+p.MAX_GAP, shift-p.MARGIN)
        for delay in (0, 30, 147):
            folder = self.folder/str(delay)
            names = [p.plan(folder, midnight+timedelta(minutes=t+delay), '52') for t in times]
            actual = [file.name for file in names if file and file.name != 'conexao.json']
            self.assertEqual(actual, [p.name(t)+'.json' for t in p.SHIFTS[:2]])
        self.google.assert_not_called()
        self.wn.assert_not_called()

    def test_delayed_check_can_reserve_only_once_after_window_opens(self):
        # O disparo de 01h23 UTC com 97 minutos de atraso entra às 03h.
        for shift in p.SHIFTS[2:4]:
            first = shift-7*H
            self.assertIsNone(p.plan(self.folder, first-timedelta(seconds=1), '51'))
            path = p.plan(self.folder, first, '52')
            self.assertEqual(path.name, p.name(shift)+'.json')
            for lag in (73, 223):
                self.assertIsNone(p.plan(self.folder, first+timedelta(minutes=lag), '53'))
        self.google.assert_not_called()
        self.wn.assert_not_called()

    def cli(self, step, at, event='push', attempt='1', **extra):
        env = dict(GITHUB_RUN_ID='52', GITHUB_EVENT_NAME=event,
                   GITHUB_RUN_ATTEMPT=attempt, RUNNER_TEMP=str(self.folder),
                   LAB_GOOGLE_WEATHER_KEY=KEY, **extra)
        out = StringIO()
        with patch.dict(os.environ, env, clear=True), redirect_stdout(out), \
             patch.object(p, 'now', return_value=at), \
             patch('sys.argv', ['product_check', step, str(self.folder)]):
            p.main()
        return out.getvalue().strip()

    def test_only_first_scheduled_run_can_reserve_or_issue(self):
        # Mesmo se o executor começar na janela do turno seguinte.
        for event, attempt in [('push','1'), ('workflow_dispatch','1'), ('schedule','2'),
                               ('schedule',''), ('','1')]:
            with self.subTest(event=event, attempt=attempt):
                self.assertEqual(self.cli('plan', AT, event, attempt), '')
                with self.assertRaisesRegex(ValueError, 'agendamento'):
                    self.cli('issue', AT, event, attempt)
        self.assertFalse((self.folder/'turnos').exists())
        self.wn.assert_not_called()
        self.google.assert_not_called()
        filename = self.cli('plan', AT, 'schedule')
        self.assertEqual(filename, p.name(T)+'.json')
        self.assertEqual(self.cli('plan', AT, 'schedule'), '')
        self.cli('issue', AT, 'schedule', RESERVATION=filename)
        self.assertEqual(self.google.call_count, 5)
        self.wn.assert_called_once()
        cache = self.folder/'turno.bin'
        (self.folder/'verificar').mkdir()
        cache.rename(self.folder/'verificar'/'turno.bin')
        self.cli('close', T+p.LAG, 'workflow_dispatch', DUE=filename)
        record = json.loads((self.folder/'turnos'/filename).read_bytes())
        self.assertEqual((record['state'], record['n']), ('scored',5))
        self.obs.assert_called_once()
        self.assertEqual(self.google.call_count, 5)
        self.wn.assert_called_once()

    def test_measurement_workflow_cannot_reserve_or_query_even_if_scheduled(self):
        base = 'owner/repo/.github/workflows/'
        for env in (dict(LAB_CEMADEN_BATCH='fresh.json'),
                    dict(GITHUB_WORKFLOW_REF=base+'medicoes.yml@refs/heads/main')):
            self.assertEqual(self.cli('plan', AT, 'schedule', **env), '')
            with self.assertRaisesRegex(ValueError, 'agendamento'):
                self.cli('issue', AT, 'schedule', **env)
        self.assertFalse((self.folder/'turnos').exists())
        self.google.assert_not_called()
        self.wn.assert_not_called()
        self.assertEqual(self.cli('plan', AT, 'schedule',
                                  GITHUB_WORKFLOW_REF=base+'produtos.yml@refs/heads/main'),
                         p.name(T)+'.json')

    def test_measurements_must_match_two_common_forecasts_before_closing(self):
        self.wn.return_value = dict.fromkeys(SITES[:2], .5)
        entry, token = p.issue(self.plan(), KEY, lambda:AT)
        with patch.object(p.rain, 'from_batch', return_value=(dict.fromkeys(SITES[2:], 0.), 'test')):
            self.assertEqual(p.close(entry, token, KEY, lambda:T+p.LAG, batch='test'), entry)
        self.obs.assert_not_called()

    def test_measurement_workflow_closes_same_reservation_once(self):
        name = self.cli('plan', AT, 'schedule')
        self.cli('issue', AT, 'schedule', RESERVATION=name)
        self.google.reset_mock()
        self.wn.reset_mock()
        folder = self.folder/'verificar'
        folder.mkdir()
        (self.folder/'turno.bin').rename(folder/'turno.bin')
        path = self.folder/'turnos'/name
        at = T+p.LAG+H
        batch = self.folder/'cemaden.json'
        env = dict(LAB_CEMADEN_BATCH=str(batch))
        rows = []
        for i, site in enumerate(p.rain.panel()):
            for end in p.rain._ends(T):
                item = p.s.station_record(site, 'CEMADEN', site['station_id'], site['latitude'],
                                          site['longitude'], None, end, at)
                item.update(model='pluviometro', duration_minutes=60, interval_start=p.s.iso(end-H),
                            quality='ok', values={'precipitation_mm': 0. if i else .1})
                rows.append(item)
        rows.pop()  # o quinto local tem só onze horas
        info = collect.save(batch, 'cemaden', rows, [], [], at, panel=p.rain.cemaden.PANEL)
        self.assertEqual(self.cli('due', at-H, 'schedule', **env), '')
        self.assertEqual(self.cli('due', AT+p.TTL, 'schedule', **env), '')
        self.assertEqual(self.cli('due', at, 'schedule', **env),
                         f'{name} 52 {int((AT+p.TTL).timestamp())}')
        self.cli('close', at, 'schedule', DUE=name, **env)
        result = json.loads(path.read_bytes())
        self.assertEqual(result['cemaden_sha256'], info['sha256'])
        self.assertEqual((result['state'], result['measured'], result['n']), ('scored', 4, 4))
        self.assertAlmostEqual(result['observed_total_mm'], 1.2)
        self.assertEqual(result['scores']['google']['hit'], 1)
        self.assertEqual(result['scores']['wn3']['false'], 3)
        self.assertEqual(self.cli('due', at, 'schedule', **env), '')
        self.assertEqual(self.cli('due', at, 'schedule'), '')
        self.obs.assert_not_called()
        self.google.assert_not_called()
        self.wn.assert_not_called()

    def test_due_uses_request_expiry_and_never_reads_an_expired_cache(self):
        name = self.cli('plan', AT, 'schedule')
        path = self.folder/'turnos'/name
        entry = dict(json.loads(path.read_bytes()), state='waiting', began=p.s.iso(AT),
                     frozen=p.s.iso(AT+timedelta(seconds=80)), common=5, google=5, wn3=5)
        path.write_bytes(p.encode(entry))
        expiry = AT + p.TTL
        self.assertEqual(self.cli('due', T+p.LAG-timedelta(seconds=1)), '')
        self.assertEqual(self.cli('due', T+p.LAG), f'{name} 52 {int(expiry.timestamp())}')
        # O arquivo seria ilegível se o comando tentasse abri-lo.
        cache = self.folder/'verificar'/'turno.bin'
        cache.parent.mkdir()
        cache.write_bytes(b'never read')
        original = Path.read_bytes
        def guard(file):
            self.assertNotEqual(file, cache)
            return original(file)
        with patch.object(Path, 'read_bytes', guard):
            self.cli('close', expiry, DUE=name)
        expired = json.loads(path.read_bytes())
        self.assertEqual(expired['state'], 'expired')
        self.assertEqual(expired['checked'], p.s.iso(expiry))
        p.check_expiry(expired, expiry)
        self.assertEqual(self.cli('due', expiry), '')
        self.obs.assert_not_called()
        self.google.assert_not_called()
        self.wn.assert_not_called()

    def test_download_failure_defers_only_while_valid(self):
        workflow = Path(__file__).resolve().parents[1]/'.github/workflows/produtos.yml'
        step = workflow.read_text().split('      - name: Conferir turnos anteriores', 1)[1]
        shell = dedent(step.split('run: |\n', 1)[1].split('\n      - name:', 1)[0])
        cache = self.folder/'verificar'/'turno.bin'
        cache.parent.mkdir()
        # O shell real só encontra os substitutos abaixo e o utilitário de limpeza.
        (self.folder/'rm').symlink_to('/bin/rm')
        mocks = """
            clock=100
            date() { echo "$clock"; }
            gh() {
              echo "download $3"
              echo pacote > "$RUNNER_TEMP/verificar/turno.bin"
              if [[ "$3" == 3 ]]; then clock=101; fi
              [[ "$3" == 2 ]]
            }
            python3() {
              [[ "$*" == "-m lab.product_check close $DATA" ]] || exit 1
              state=sem_arquivo
              if [[ -f "$RUNNER_TEMP/verificar/turno.bin" ]]; then state=com_arquivo; fi
              echo "close $DUE $state"
            }
        """
        # Falha transitória, sucesso, falha no limite, já vencido e falha com sobra.
        (self.folder/'due').write_text(''.join(
            f'2026120{i}-10.json {i} {end}\n' for i, end in enumerate([101,101,101,101,102], 1)))
        result = subprocess.run(['/bin/bash', '-euo', 'pipefail', '-c', mocks + shell],
            cwd=self.folder, env=dict(PATH=str(self.folder), RUNNER_TEMP=str(self.folder),
                                      DATA=str(self.folder)), text=True, capture_output=True, check=True)
        calls = [s for s in result.stdout.splitlines() if not s.startswith('::warning::')]
        self.assertEqual(calls, ['download 1', 'download 2', 'close 20261202-10.json com_arquivo',
                                 'download 3', 'close 20261203-10.json sem_arquivo',
                                 'close 20261204-10.json sem_arquivo', 'download 5'])
        self.assertFalse(cache.exists())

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
        expired = p.close(row,token,KEY,lambda:next(timer))
        self.assertEqual(expired['state'],'expired')
        self.assertEqual(expired['checked'],p.s.iso(AT+p.TTL))
        p.check_expiry(expired, AT+p.TTL)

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

    def test_reject_invalid_volumes_before_rounding(self):
        for i in range(3):
            for value in (True, False, -1e-8, float('inf'), float('nan'), None, '0'):
                with self.subTest(source=i, value=value), self.assertRaises(ValueError):
                    series = [dict(a=0., b=0.) for _ in range(3)]
                    series[i]['a'] = value
                    p.score(*series)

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
