"""Provas pequenas sem rede para impedir contaminação entre as janelas."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import immediate_skill as skill, immediate_skill_replay as replay, sources as s


def row(start, point='A', mm=0, lead=60):
    cut = start-lead*replay.MIN
    return dict(point=point, start=s.iso(start), lead=lead, decision=s.iso(cut),
                gauge=0, gauge_end=s.iso(cut-replay.HOUR),
                gauge_known=s.iso(cut-replay.MIN), goes=0.,
                scan_end=s.iso(cut-10*replay.MIN), flashes=0,
                mm=mm, label_known=s.iso(start+replay.HOUR+replay.MIN),
                split='train' if start+replay.HOUR <= replay.LOCK else 'test')


class LeakageTests(unittest.TestCase):
    def setUp(self):
        self.past = row(replay.FIRST, mm=1)
        self.future = row(replay.LOCK+2*replay.HOUR)

    def test_label_does_not_change_forecast(self):
        a, p = skill.compare([self.past, self.future])
        b, q = skill.compare([self.past, dict(self.future, mm=20)])
        self.assertEqual(a['60']['model'], b['60']['model'])
        self.assertEqual(p[0]['methods'], q[0]['methods'])
        self.assertNotEqual(a['60']['test']['wet'], b['60']['test']['wet'])

    def test_label_must_be_known_before_fit(self):
        with self.assertRaises(ValueError):
            skill.compare([dict(self.past, label_known=s.iso(replay.LOCK))])

    def test_forbid_overlap_and_repeated_targets(self):
        with self.assertRaises(ValueError):
            skill.compare([self.future, self.future])
        with self.assertRaises(ValueError):
            skill.compare([row(replay.LOCK, lead=120)])
        self.assertTrue(all(t+replay.HOUR <= replay.LOCK or d >= replay.LOCK
                            for t, _, d in replay.schedule()))

    def test_no_future_feature(self):
        for key in ('gauge_known', 'scan_end'):
            with self.assertRaises(ValueError):
                skill.validate(dict(self.future, **{key:self.future['start']}))
        cut = replay.FIRST
        visible = {(1, cut-replay.HOUR):(2, cut+replay.MIN),
                   (1, cut-2*replay.HOUR):(0, cut-replay.MIN)}
        self.assertEqual(replay.previous(visible, 1, cut)[0], 0)
        self.assertIsNone(replay.previous(visible, 1, cut+4*replay.HOUR)[0])

    def test_missing_is_not_zero(self):
        missing = dict(self.future, flashes=None, point='B')
        groups, pairs = skill.compare([self.past, self.future, missing])
        report = groups['60']['test']
        self.assertEqual((report['opportunities'],report['pairs']), (2,1))
        self.assertEqual(len(pairs), 1)
        self.assertTrue(all(m['n'] == 1 for m in report['methods'].values()))
        self.assertIsNone(skill.binary_methods(skill.signals(1, None, 1)))

    def test_each_source_and_consensus(self):
        for key, bits in [('persistence', (1,0,0)), ('goes_persistence',(0,1,0)),
                          ('flashes_only',(0,0,1))]:
            values = skill.binary_methods(skill.signals(*bits))
            self.assertEqual(values[key], 1)
            self.assertEqual(values['agreement'], 0)
        self.assertEqual(skill.binary_methods(skill.signals(.2,.2,0))['agreement'],1)

    def test_invalid_label_and_unknown_training(self):
        with self.assertRaises(ValueError):
            skill.validate(dict(self.future,mm=float('nan')))
        self.assertNotIn('joint',skill.compare([self.future])[1][0]['methods'])

    def test_empty_receipts(self):
        with TemporaryDirectory() as folder:
            report = skill.archive_report(Path(folder), replay.CUT)
            self.assertEqual(report['issues'], 0)
            self.assertIn('Ainda faltam',skill.markdown(report))

    def test_four_leads_on_identical_station_hours(self):
        complete = [row(replay.LOCK+3*replay.HOUR, lead=lead) for lead in replay.LEADS]
        unpaired = row(replay.LOCK+3*replay.HOUR, point='B', lead=15)
        with TemporaryDirectory() as folder:
            report = skill.write_comparison(complete + [unpaired], {}, Path(folder))
        self.assertEqual(report['leads']['15']['test']['pairs'], 2)
        self.assertEqual({r['pairs'] for r in report['across_leads'].values()}, {1})

    def test_native_windows_preserve_missing_inputs(self):
        start = replay.LOCK
        doc = dict(decision=s.iso(start),
                   sources=dict(blu={'rows':{}, 'status':'empty'},
                                goes=dict(status='received', ends=[1, 2, 3]),
                                glm=dict(status='partial')),
                   rows={'A':dict(goes={'rates':[0, 0, .4]}, flashes=0)})
        quarter = skill.native_signals(doc, 'A', 15)
        self.assertEqual(quarter, dict(gauge=None, glm=None, goes=False))
        self.assertEqual(skill.native_signals(doc, 'A', 30)['goes'], True)
        self.assertIsNone(skill.binary_methods(quarter))

    def test_catalog_requires_publication_by_decision(self):
        cut = replay.FIRST
        prefix = replay.abi._enterprise_prefix(cut-replay.MIN)
        body = f"""<ListBucketResult><Name>{replay.abi.BUCKET}</Name>
            <Prefix>{prefix}</Prefix><IsTruncated>false</IsTruncated>
            <Contents><Key>{prefix}RRQPEF_v1r1_g19_s202612191740216_e202612191749526_c202612191751214.nc</Key>
            <Size>1234</Size><LastModified>2026-12-19T18:01:00Z</LastModified></Contents></ListBucketResult>"""
        self.assertIsNone(replay.scan(body.encode(), cut))
        early = body.replace('18:01:00','17:52:00')
        self.assertIsNotNone(replay.scan(early.encode(), cut))


if __name__ == '__main__':
    unittest.main()
