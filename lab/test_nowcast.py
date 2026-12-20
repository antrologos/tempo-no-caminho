"""Casos sem rede para emissão, cobertura e avaliação de curtíssimo prazo."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import advection as a, nowcast as n
from .test_advection import storm, START

M = n.MIN
NOW = START + 7*M
POINT = 'Vorstadt'
ID = next(iter(n.shadow.SITES))


def page(reading=START, values=('0.2', '0.4', '0.8'), repeated=False):
    date = reading.astimezone(n.ZoneInfo('America/Sao_Paulo'))
    cols = ['Estação', 'Região', 'Hora da Leitura', '15min', '30min', '1h', '12h', '24h', '168h']
    head = ''.join(f'<th>{col}</th>' for col in cols)
    cells = ''.join(f'<td data-sort="{mm}">{mm.replace(".", ",") if mm != "None" else "-"}</td>'
                    for mm in values)
    row = (f'<tr><td>{POINT}</td><td>Leste</td>'
           f'<td data-sort="{date:%Y-%m-%d %H:%M}">{date:%d/%m/%Y %H:%M}</td>'
           f'{cells}<td>-</td><td>-</td><td>-</td></tr>')
    return f'<table id="tabela_pluvio_stations"><tr>{head}</tr>{row*(2 if repeated else 1)}</table>'.encode()


def glm(**changes):
    site = n.SITES[POINT]
    times = dict(window_start=n.s.iso(NOW-11*M), window_end=n.s.iso(NOW-M),
                 latest_at=n.s.iso(NOW-M), generated_at=n.s.iso(NOW))
    data = dict(schema=1, source=n.lightning.SOURCE, coverage='complete',
                received=30, expected=30, bounds=n.lightning.BOUNDS, domain=n.lightning.DOMAIN,
                flashes=[[int((NOW-2*M).timestamp()), site['latitude'], site['longitude']]], **times)
    return n.encode(dict(data, **changes))


def moving(*args):
    return [(stamp, {POINT: field, ID: field}) for stamp, field in storm()]


class ImmediateTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def issue(self, now=NOW, **changes):
        options = dict(clock=lambda: now, fetch=lambda: page(now-7*M), radar=None)
        return n.issue(self.folder, self.folder, **dict(options, **changes))

    def test_native_quarters_missing_bad_context_and_local_time(self):
        raw = page(START+5*M, ('0.0', 'None', '0.8'))
        item = n.parse_blu(raw, NOW)[POINT]
        self.assertEqual(item, dict(end=n.s.iso(START+5*M), mm={'15':0, '60':.8}))
        self.assertFalse(n.parse_blu(page(START+10*M), NOW))
        self.assertFalse(n.parse_blu(page(START-15*M), NOW))
        self.assertFalse(n.parse_blu(page(values=('0.4', '0.2', '0.8')), NOW))
        self.assertFalse(n.parse_blu(page().replace(b'>0,2<', b'>0,0<'), NOW))
        self.assertFalse(n.parse_blu(page().replace(b'Leste', b'Sul'), NOW))
        for bad in (page(repeated=True), page().replace(b'15min', b'5min'), b''):
            with self.assertRaises(ValueError):
                n.parse_blu(bad, NOW)

    def test_glm_fresh_complete_bounded_and_stale(self):
        path = self.folder/'lightning.json'
        path.write_bytes(glm())
        self.assertEqual(n.flashes(self.folder, NOW)[1][POINT], 1)
        path.write_bytes(glm(flashes=[]))
        self.assertEqual(n.flashes(self.folder, NOW)[1][POINT], 0)
        self.assertFalse(n.flashes(self.folder, NOW+15*M)[1])
        for raw in (glm(received=29), glm(coverage='partial'), glm(flashes=[[0, 0., -45.]]),
                    glm(bounds=[0, 0, 1, 1]), glm(generated_at=n.s.iso(NOW+M)), b'?'):
            path.write_bytes(raw)
            self.assertFalse(n.flashes(self.folder, NOW)[1])

    def test_integrate_rates_and_reject_unsupported_path_per_duration(self):
        frames = storm(dx=4)
        short = a.forecast_interval(frames, START+M, 15)
        long = a.forecast_interval(frames, START+M, 120)
        self.assertEqual(short['status'], 'ok')
        self.assertGreater(short['mm'], short['persistence_mm'])
        self.assertAlmostEqual(short['persistence_mm']*8, long['persistence_mm'])
        self.assertEqual(a.forecast(frames, START+M)['status'], 'invalid_time')
        self.assertEqual(a.forecast_interval(storm(dx=6), START, 120)['status'], 'outside_grid')
        self.assertEqual(a.forecast_interval(storm(), START, 60), a.forecast(storm(), START))
        with self.assertRaises(ValueError):
            a.forecast_interval(storm(), START, 1)

    def test_issue_once_and_two_distinct_windows(self):
        (self.folder/'lightning.json').write_bytes(glm())
        self.assertEqual(self.issue(goes=moving), 'issued')
        self.assertEqual(self.issue(fetch=lambda: self.fail('nova consulta')), 'already_issued')
        doc, = list(n.issued(self.folder, START, NOW))
        self.assertEqual(n.utc(doc['immediate']), NOW+2*M)
        self.assertEqual(n.utc(doc['start']), START+15*M)
        row = doc['rows'][POINT]
        self.assertAlmostEqual(row['goes']['toward_degrees'], 90)
        self.assertAlmostEqual(row['goes']['speed_kmh'], 24)
        self.assertEqual(row['flashes'], 1)
        self.assertGreater(row['combined']['15'], .2)
        self.assertNotEqual(row['combined'], row['immediate'])
        self.assertEqual(doc['rows'][ID]['combined'], row['goes']['motion'])
        self.assertEqual(doc['rows']['Glória']['immediate'], dict.fromkeys(('15','30','60','120')))
        self.assertEqual(len(row['goes']['rates']), 3)
        self.assertFalse(list(n.issued(self.folder, START, NOW-M)))

    def test_failure_or_expired_source_never_means_zero(self):
        def down(*args):
            raise OSError()
        self.assertEqual(self.issue(fetch=down, goes=down, radar=down), 'issued')
        doc, = n.issued(self.folder, START, NOW)
        self.assertIsNone(doc['rows'][POINT]['combined']['15'])
        self.assertFalse(n.fields(moving, START+21*M)[1])
        self.assertFalse(n.fields(moving, START-M)[1])
        self.assertFalse(n.report(self.folder, NOW)['publish_allowed'])

    def test_retry_only_transient_and_classify_municipal_failures(self):
        denied = n.HTTPError(n.BLU, 403, 'denied', {}, None)
        tls = n.URLError(n.ssl.SSLError('invalid'))
        for exc, label, tries in [(TimeoutError(), 'timeout', 2), (denied, 'rejected', 1),
                                  (tls, 'tls', 1), (OSError(), 'network', 2)]:
            with patch.object(n, 'urlopen', side_effect=exc) as call, patch.object(n, 'sleep'):
                with self.assertRaises(OSError):
                    n.fetch_blu()
                self.assertEqual(call.call_count, tries)
                self.assertEqual(n.blu_failure(exc), label)
        self.issue(fetch=lambda: b'bad data')
        result = n.report(self.folder, NOW)
        self.assertEqual(result['sources']['blu'], {'format': 1})
        self.assertIn('página incompatível', n.markdown(result))

    def test_missing_slots_are_separate_from_measurements(self):
        self.assertEqual(n.report(self.folder, NOW)['slots'], 0)
        self.issue()
        self.assertEqual(n.report(self.folder, NOW)['missing_slots'], 0)
        self.issue(NOW+30*M)
        result = n.report(self.folder, NOW+30*M)
        self.assertEqual((result['issues'], result['slots'], result['missing_slots']), (2, 3, 1))
        self.assertEqual(n.report(self.folder, NOW+60*M)['missing_slots'], 2)

    def test_capture_in_closed_minute_waits_before_requesting_inputs(self):
        now = [START + 14*M + n.timedelta(seconds=43)]
        steps = []

        def wait(seconds):
            steps.append(seconds)
            now[0] += n.timedelta(seconds=seconds)

        def read():
            steps.append('fetch')
            return page(reading=now[0])

        status = n.capture(self.folder, self.folder, clock=lambda: now[0], pause=wait,
                           fetch=read, radar=None)
        self.assertEqual(steps, [17, 'fetch'])
        self.assertEqual(status, 'issued')
        self.assertFalse(n.filename(self.folder, START+15*M).exists())
        doc, = list(n.issued(self.folder, START, START+30*M))
        self.assertEqual(n.utc(doc['start']), START+30*M)
        self.assertEqual(n.utc(doc['decision']), START+15*M)
        self.assertEqual(n.capture(self.folder, self.folder, clock=lambda: now[0], pause=self.fail,
                                   fetch=self.fail), 'already_issued')

    def test_deadline_and_corrupt_record(self):
        self.assertEqual(self.issue(START+14*M), 'outside_window')
        times = iter([NOW, NOW, NOW, NOW, START+15*M])
        self.assertEqual(self.issue(clock=lambda: next(times)), 'missed_deadline')
        self.issue()
        path = n.filename(self.folder, START+15*M)
        doc, _ = n.shadow.unseal(path)
        path.unlink()
        doc['sealed'] = doc['start']
        n.shadow.seal(path, doc)
        with self.assertRaises(ValueError):
            list(n.issued(self.folder, START, START+30*M))

    def test_goes_unavailability_categories(self):
        def empty(*args):
            raise n.goes_rain.Unavailable('nenhum quadro GOES-19 disponível no corte')
        self.issue(goes=empty)
        result = n.report(self.folder, NOW)
        self.assertEqual(result['sources']['goes']['no_eligible_scans'], 1)
        self.assertIn('catálogo sem quadros elegíveis', n.markdown(result))

    def test_matching_exactly_without_rescaling_or_shifting(self):
        obs = {(POINT, START+60*M, 60): 2.4, (POINT, START+20*M, 15): .2}
        self.assertIsNone(n.blu_amount(obs, POINT, START, 15))
        self.assertIsNone(n.blu_amount(obs, POINT, START, 30))
        self.assertIsNone(n.blu_amount(obs, POINT, START, 120))
        obs[POINT, START+90*M, 30] = 1.6
        obs[POINT, START+105*M, 15] = .6
        obs[POINT, START+120*M, 15] = 0.
        self.assertAlmostEqual(n.blu_amount(obs, POINT, START, 120), 4.6)

    def test_prospective_only_new_pairs_by_duration(self):
        self.issue()
        start = START + n.STEP
        early = n.report(self.folder, start+15*M)['scores']['blumenau']['15']['combined']
        self.assertEqual((early['closed'], early['measured'], early['common']), (8,0,0))
        for delay in (15,30,60,120):
            self.issue(start+delay*M+7*M)
        result = n.report(self.folder, start+127*M)
        json.dumps(result, allow_nan=False)
        self.assertIn('15, 30, 60 e 120', n.markdown(result))
        for duration in ('15','30','60','120'):
            group = result['scores']['blumenau'][duration]
            self.assertGreaterEqual(group['combined']['common'], 1)
            self.assertEqual(group['combined']['test']['mae'], 0)
            self.assertEqual(group['goes']['common'], 0)
        self.assertEqual(result['scores']['blumenau']['120']['combined']['common'], 1)

    def test_national_requires_complete_hours(self):
        self.issue()
        self.issue(START+51*M, goes=lambda *args: [(t+45*M, g) for t,g in moving()])
        def measure(obs, point, end):
            return .2 if point == ID and end == START+120*M else None
        with patch.object(n.shadow, 'records', return_value=(None, None, {})), \
                patch.object(n.shadow, 'observation', side_effect=measure):
            result = n.report(self.folder, START+181*M, self.folder)['scores']['national']
        self.assertEqual(set(result), {'60','120'})
        self.assertEqual(result['60']['combined']['closed'], len(n.shadow.SITES))
        self.assertEqual(result['60']['combined']['common'], 1)
        self.assertEqual(result['120']['combined']['common'], 0)

    def test_comparison_tracks_false_alarms_on_common_pairs_only(self):
        self.assertFalse(n.electrical_signal(0, 12))
        self.assertTrue(n.electrical_signal(.05, 1))
        self.assertFalse(n.electrical_signal(.1, 0))
        self.assertIsNone(n.electrical_signal(.1, None))
        scores = n.comparisons()
        row = dict(last_15_mm=.1, flashes=2, combined={'15':.1}, combined_glm={'15':True},
                   goes=n.extrapolate([], POINT, START), radar=n.extrapolate([], POINT, START))
        n.compare(scores, row, 15, 0, True)
        n.compare(scores, dict(row, flashes=None, combined_glm={'15':None}), 15, 1, True)
        n.compare(scores, row, 15, None, True)
        result = scores['glm'].summary()
        self.assertEqual(result['common'], 1)
        self.assertEqual(result['test']['false_alarms'], 1)
        self.assertEqual(result['base']['false_alarms'], 0)
        self.assertIsNone(result['test']['mae'])
