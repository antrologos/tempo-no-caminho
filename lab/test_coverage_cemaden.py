"""Diagnóstico dos manifestos do Cemaden, inclusive lotes interrompidos sem linhas."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import collect, coverage, sources
from .collect import HOUR
from .science.archive import utc


NOW = utc("2026-12-31T14:30:00Z")


class CemadenCollection(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def batch(self, ago, responses, errors, *, extra=True):
        prefix = "cemaden-extra" if extra else "cemaden"
        stamp = NOW - ago*HOUR
        path = self.root / stamp.strftime(f"%Y/%m/%d/{prefix}-%H.json")
        collect.save(path, "cemaden", [], [{"records": 0}] * responses, errors, stamp,
                     panel=sources.EXTRA if extra else sources.CEMADEN)

    def test_interrupted_batches_do_not_invent_measurements_or_repeat_requests(self):
        self.batch(3, 40, [{"reason": "sem medição recente"}], extra=False)
        errors = [{"reason": "URLError"}] * 4
        self.batch(12, 20, errors + [{"reason": "coleta interrompida", "pending": 36}])
        self.batch(3, 0, errors + [{"reason": "coleta interrompida", "pending": 56}])
        report = coverage.report(self.root, NOW)
        groups = report["cemaden_collection"]
        self.assertEqual(groups["extra"], dict(
            batches=2, responses=20, no_recent_measurement=0, transport_errors=8,
            other_errors=0, interrupted=2, pending=92, without_response=1,
            last_without_response=sources.iso(NOW-3*HOUR)))
        self.assertEqual(groups["original"]["responses"], 40)
        self.assertEqual(groups["original"]["no_recent_measurement"], 1)
        self.assertEqual(groups["original"]["transport_errors"], 0)
        self.assertEqual(groups["original"]["other_errors"], 0)
        self.assertIsNone(groups["original"]["last_without_response"])
        self.assertEqual(report["24"]["total"]["dry"], 0)
        self.assertEqual(report["24"]["total"]["reported"], 0)
        self.assertIn("| Ampliação | 2 | 20 | 0 | 8 | 0 | 2 | 92 | 1 | 2026-12-31T11:30:00Z |",
                      coverage.markdown(report))

    def test_cutoff_and_error_categories(self):
        for ago in (24, 23, 2, -1):
            self.batch(ago, 0, [{"reason": "TimeoutError"}])
        self.batch(0, 1, [{"reason": "ValueError"}, {"reason": "HTTP 429"}])
        groups = coverage.report(self.root, NOW, start=NOW-2*HOUR)["cemaden_collection"]
        self.assertEqual(groups["original"]["batches"], 0)
        self.assertEqual(groups["extra"], dict(
            batches=3, responses=1, no_recent_measurement=0, transport_errors=2,
            other_errors=2, interrupted=0, pending=0, without_response=2,
            last_without_response=sources.iso(NOW-2*HOUR)))
