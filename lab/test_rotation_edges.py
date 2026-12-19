"""Rodadas nacionais que atravessam mudanças de hora ou de data UTC."""
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect as c, rotation, sources as s


MINUTE = timedelta(minutes=1)
MIDNIGHT = datetime(2027, 1, 1, tzinfo=s.UTC)
PANELS = (("forecasts", s.POINTS), ("forecasts-gauges", s.STATIONS),
          ("forecasts-cemaden", s.CEMADEN))


class RotationEdges(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def save(self, index, end, *, start=None, panel=None, errors=None, empty=False):
        prefix, default = PANELS[index]
        directory = self.root / (start or end).strftime("%Y/%m/%d")
        path = directory / f"{prefix}-{start or end:%H}.json"
        row = dict(point_id="A", quality="ok", model="test", retrieved_at=s.iso(end))
        c.save(path, "forecasts", [] if empty else [row], [], errors or [], end,
               panel=panel or default)
        return path

    def test_hour_boundary(self):
        tick = MIDNIGHT + 10*c.HOUR
        self.save(0, tick - 2*MINUTE)
        self.save(1, tick + MINUTE, start=tick - MINUTE)
        self.save(2, tick + 2*MINUTE)
        self.assertEqual(rotation.decision(self.root, tick + 3*MINUTE),
                         (False, "rodada do período já disponível"))

    def test_year_boundary_and_next_period(self):
        self.save(0, MIDNIGHT - 3*MINUTE)
        self.save(1, MIDNIGHT + MINUTE)
        self.save(2, MIDNIGHT + 2*MINUTE)
        self.assertFalse(rotation.decision(self.root, MIDNIGHT + 96*MINUTE)[0])
        self.assertTrue(rotation.decision(self.root, MIDNIGHT + 97*MINUTE)[0])

    def test_never_join_different_periods_or_attempts(self):
        start = MIDNIGHT + 97*MINUTE
        self.save(0, start - MINUTE)
        self.save(1, start)
        self.save(2, start + MINUTE)
        self.assertTrue(rotation.decision(self.root, start + MINUTE)[0])
        self.save(0, start + c.HOUR)
        self.assertTrue(rotation.decision(self.root, start + c.HOUR)[0])
        self.save(1, start + 2*c.HOUR)
        self.save(2, start + 2*c.HOUR + MINUTE)
        self.assertTrue(rotation.decision(self.root, start + 3*c.HOUR)[0])

    def test_required_panel_must_be_successful_and_current(self):
        self.save(0, MIDNIGHT)
        self.save(1, MIDNIGHT)
        self.save(2, MIDNIGHT, errors=[{"reason": "URLError"}])
        self.assertTrue(rotation.decision(self.root, MIDNIGHT)[0])
        tick = MIDNIGHT + c.HOUR
        self.save(0, tick)
        self.save(1, tick, empty=True)
        self.save(2, tick)
        self.assertTrue(rotation.decision(self.root, tick)[0])
        tick += c.HOUR
        self.save(0, tick, panel=s.CEMADEN)
        self.save(1, tick)
        self.save(2, tick)
        self.assertTrue(rotation.decision(self.root, tick)[0])

    def test_extra_panel_in_future_or_corrupt(self):
        self.save(0, MIDNIGHT - 2*MINUTE)
        self.save(1, MIDNIGHT - MINUTE)
        path = self.save(2, MIDNIGHT + MINUTE)
        with self.assertRaisesRegex(ValueError, "futuro"):
            rotation.decision(self.root, MIDNIGHT)
        path.with_suffix(".jsonl.gz").write_bytes(b"danificado")
        with self.assertRaisesRegex(ValueError, "corrompido"):
            rotation.decision(self.root, MIDNIGHT + MINUTE)

    def test_rolling_quota_across_midnight(self):
        ledger = [{"time": (MIDNIGHT - c.HOUR).timestamp(), "cost": c.BUDGET}]
        c.atomic(self.root / "2026/12/31/quota.json", c.encode(ledger))
        self.assertFalse(rotation.decision(self.root, MIDNIGHT)[0])
        self.assertTrue(rotation.decision(self.root, MIDNIGHT + 23*c.HOUR)[0])

    def test_output_includes_actual_run_start_even_when_skipping(self):
        output = self.root / "output"
        args = ["rotation", "--data", str(self.root), "--output", str(output)]
        for i in range(3):
            self.save(i, MIDNIGHT)
        now = MIDNIGHT + 11*MINUTE
        with patch("sys.argv", args), patch.object(s, "now", return_value=now), redirect_stdout(StringIO()):
            rotation.main()
        self.assertEqual(dict(line.split("=", 1) for line in output.read_text().splitlines()),
                         {"capture": "false", "start": "2027-01-01T00:11:00Z"})
