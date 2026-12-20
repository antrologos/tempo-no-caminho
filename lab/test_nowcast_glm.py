"""A reposição de raios só pode afetar uma janela futura e deve caber na rodada."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import nowcast as n, nowcast_glm as g
from .test_nowcast import M, NOW, START, POINT, glm, page


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cache = self.root / "lightning.json"

    def recover(self, t=NOW):
        return g.recover(self.root, t, n.next_slot(t), n.flashes, lambda: t)

    def test_good_cache_and_short_deadline_never_fetch(self):
        with patch.object(g.lightning, "capture") as call:
            self.cache.write_bytes(glm(flashes=[]))
            _, meta, counts = self.recover()
            self.assertEqual(meta["route"], "cache")
            self.assertEqual(counts[POINT], 0)
            self.cache.unlink()
            _, meta, counts = self.recover(START+12*M)
            self.assertEqual(meta["route"], "insufficient_time")
            self.assertFalse(counts)
            call.assert_not_called()

    def test_direct_does_not_modify_cache_or_replace_an_issue(self):
        self.cache.write_bytes(glm(coverage="partial", received=1))
        original = self.cache.read_bytes()
        now = [NOW]

        def refresh(**kwargs):
            now[0] += n.timedelta(seconds=20)
            return json.loads(glm(generated_at=n.s.iso(now[0])))

        def issue():
            return n.issue(self.root, self.root, clock=lambda: now[0], fetch=lambda: page(), recover_glm=True)

        with patch.object(g.lightning, "capture", side_effect=refresh) as call:
            self.assertEqual(issue(), "issued")
            self.assertEqual(issue(), "already_issued")
            call.assert_called_once()
        self.assertEqual(self.cache.read_bytes(), original)
        report = n.report(self.root, now[0])
        doc = report["latest"]
        self.assertEqual(doc["decision"], n.s.iso(now[0]))
        self.assertEqual(doc["sources"]["glm"]["cache_status"], "partial")
        self.assertEqual(report["glm_routes"]["direct"], 1)
        self.assertEqual(doc["rows"][POINT]["flashes"], 1)
        self.assertIn("recuperado na NOAA", n.markdown(report))

    def test_partial_future_or_failed_does_not_mean_no_flashes(self):
        for invalid in (glm(received=29), glm(coverage="partial"), glm(degraded=1),
                        glm(generated_at=n.s.iso(NOW+M)), glm(errors={"timeout": 1})):
            with patch.object(g.lightning, "capture", return_value=json.loads(invalid)):
                _, meta, counts = self.recover()
                self.assertEqual(meta["route"], "failed")
                self.assertFalse(counts)
        with patch.object(g.lightning, "capture", side_effect=TimeoutError):
            self.assertEqual(n.issue(self.root, self.root, clock=lambda: NOW,
                                     fetch=lambda: page(), recover_glm=True), "issued")
        doc = n.report(self.root, NOW)["latest"]
        self.assertIsNone(doc["rows"][POINT]["flashes"])
        self.assertIsNotNone(doc["rows"][POINT]["combined"]["15"])

    def test_budget_counts_attempts_and_reserves_bytes_before_fetch(self):
        def simulate(**kwargs):
            for i in range(100):
                kwargs["fetch"]("unused")
            self.fail("Orçamento não aplicado")

        for requests, capacity, expected in ((2, 10_000_000, 2), (5, g.lightning.MAX_FILE+1, 1)):
            with patch.object(g, "MAX_REQUESTS", requests), patch.object(g, "MAX_BYTES", capacity), \
                    patch.object(g.lightning, "_get", return_value=b"AB") as get, \
                    patch.object(g.lightning, "capture", side_effect=simulate):
                _, meta, _ = self.recover()
                self.assertEqual(meta["route"], "failed")
                self.assertEqual(meta["requests"], expected)
                self.assertEqual(get.call_count, expected)

    def test_automatic_collection_waits_before_fetch_if_under_two_minutes(self):
        now = [START+13*M+n.timedelta(seconds=30)]
        requests = []

        def wait(seconds):
            now[0] += n.timedelta(seconds=seconds)

        def fetch():
            requests.append(now[0])
            return page(reading=now[0])

        self.assertEqual(n.capture(self.root, self.root, clock=lambda: now[0],
                                   pause=wait, fetch=fetch, radar=None), "issued")
        self.assertEqual(requests, [START+15*M])
        self.assertFalse(n.filename(self.root, START+15*M).exists())
        self.assertTrue(n.filename(self.root, START+30*M).exists())
