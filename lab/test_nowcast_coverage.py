from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from . import nowcast as n, nowcast_coverage as c, nowcast_gap as gap
from .test_nowcast import START, M, NOW, POINT, ID, moving, page


class CoverageTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def issue(self, now, images=None):
        self.assertEqual(n.issue(self.root, self.root, clock=lambda: now, fetch=lambda: page(now-7*M),
                                 goes=images, radar=None), "issued")

    def test_nonoverlap_and_open_windows(self):
        self.issue(NOW, moving)
        full = n.report(self.root, NOW)
        self.assertEqual(full["advance"]["extra"], 0)
        self.assertEqual(full["advance"]["slots"], 1)
        last = n.report(self.root, START+65*M)
        self.assertEqual(last["missing_slots"], 3)
        a = last["advance"]
        self.assertEqual(a["extra"], 6)
        self.assertEqual(a["with_backup"], 3)
        self.assertEqual(a["scores"]["national60"]["45"]["closed"], 0)
        self.assertEqual(a["scores"]["local15"]["15"]["closed"], 1)
        self.assertEqual(a["scores"]["local15"]["15"]["measured"], 0)
        self.assertIn("Previsões antecipadas", n.markdown(last))
        self.assertEqual(n.report(self.root, START+90*M)["advance"]["extra"], 6)

    def test_no_retroactive_filling_or_double_counting(self):
        self.issue(NOW, moving)
        self.issue(NOW+15*M, moving)
        a = n.report(self.root, START+60*M)["advance"]
        self.assertEqual((a["no_issue"], a["with_backup"]), (2, 2))
        # A leitura de movimento de NOW ficou antiga na segunda rodada.
        self.assertEqual(a["extra"], 5)
        self.assertNotIn("15", a["scores"]["local15"])

    def test_invalid_target(self):
        self.issue(NOW, moving)
        doc, = n.issued(self.root, START, NOW)
        doc["advance"]["targets"][doc["start"]] = {}
        with self.assertRaises(ValueError):
            c.collect({}, doc)

    def test_latest_eligible_and_correct_label(self):
        self.issue(NOW, moving)
        doc, = n.issued(self.root, START, NOW)
        idx = {}
        c.collect(idx, doc)
        target = START+60*M
        later = dict(doc, start=n.s.iso(START+30*M), sealed=n.s.iso(START+20*M))
        later["advance"] = dict(model=c.MODEL, targets={n.s.iso(t): {ID: {"60":[.4, "goes", "persistence"]}}
                                                      for t in c.starts(START+30*M)})
        c.collect(idx, later)
        c.collect(idx, doc)
        self.assertEqual(idx[target, ID, 60], (30, .4, "persistence"))
        results = c.summarize(idx, {START+15*M: {}}, target, target+60*M, n.SITES, n.NEIGHBORHOODS,
                              lambda point, end, m: .2 if point == ID and end == target+60*M else None)
        self.assertEqual(results["scores"]["national60"]["30"]["hits"], 1)

    def test_alternate_municipal_request(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status = 200
        response.geturl.return_value = n.blu_map.URL
        response.read.return_value = b'[]'
        with patch.object(n, "sleep"), patch.object(n, "urlopen", side_effect=[TimeoutError(), response]) as f:
            self.assertEqual(n.fetch_blu(), b'[]')
            self.assertEqual([call.args[0].full_url for call in f.call_args_list], [n.BLU, n.blu_map.URL])
            self.assertEqual(n.parse_blu(b'[]', NOW), {})


class ScheduleTests(TestCase):
    def test_early_only_if_previous_also_missing(self):
        start = int(START.timestamp())
        self.assertFalse(gap.due(START, lambda t: t == start))
        self.assertTrue(gap.due(START, lambda t: False))
        self.assertTrue(gap.due(START+9*M, lambda t: t == start))
        self.assertFalse(gap.due(START+9*M, lambda t: True))
        self.assertFalse(gap.due(START+9*M, lambda t: None))
        self.assertTrue(gap.due(START+14*M, lambda t: False))

    def test_ignore_access_or_transport_failure(self):
        with patch.dict(gap.os.environ, GITHUB_REPOSITORY="fixture/repo"):
            for code, wanted in ((404, False), (200, True), (403, None), (429, None), (500, None)):
                with patch.object(gap.subprocess, "run", return_value=SimpleNamespace(stdout=f"HTTP/2 {code}")):
                    self.assertIs(gap.exists(0), wanted)
