"""Ciclo local, relógio e respostas simulados. Nenhuma chamada externa."""
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import private_cycle as cycle, prospective as p, sources as s

H = cycle.HOUR
NOW = datetime(2026, 12, 20, 12, 10, tzinfo=s.UTC)


class PrivateCycle(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)/"data"
        self.root.mkdir()
        self.patch(p, "PRIVATE", self.root.parent/"private")
        self.patch(s, "now", lambda: NOW)
        self.get = self.patch(s, "get", side_effect=AssertionError("rede"))
        self.sites = {r["point_id"]: r for r in s.stations() if r["point_id"] in ("IN81680", "IN86988")}
        self.obs = {pid: {} for pid in self.sites}
        self.readings = self.patch(cycle.coverage, "readings", return_value=self.obs)
        self.op = self.patch(cycle.comparison, "operational", side_effect=self.operational)

    def patch(self, obj, field, *args, **kwargs):
        change = patch.object(obj, field, *args, **kwargs)
        self.addCleanup(change.stop)
        return change.start()

    def operational(self, root, first, sealed, now):
        end = first.replace(minute=0) + 2*H
        return ({(pid, end): 1 for pid in self.sites},
                dict(decision_at=s.iso(first), generated_at=s.iso(first), release="test", engine="fixture"))

    def record(self, start, *, dated=True, sealed=True, y=1):
        folder = p.directory(self.root, start.date().isoformat() if dated else None)
        p.create(folder/"reservation.json", {"reserved_at": s.iso(start)})
        if not sealed:
            return folder
        end = start.replace(minute=0) + 2*H
        rows = [dict(id=pid, end=s.iso(end), wn=[2, 0, .5, 1, 1.5, 2], best=0) for pid in self.sites]
        record = dict(panel=s.digest(s.STATIONS.read_bytes()), rows=rows,
                      wn=[s.WN3, s.iso(start), "mock"], best=["best_match", s.iso(start), "mock"])
        p.create(folder/"forecast.json", record)
        p.create(folder/"seal.json", dict(at=s.iso(start), sha256=s.digest(p.encode(record))))
        for pid in self.sites:
            self.obs[pid][end] = {"precipitation_mm": y}
        return folder

    def test_empty_default_does_not_create_private_store(self):
        first = cycle.run(self.root)
        self.assertEqual(first["mature"]["n"], 0)
        self.assertFalse(p.PRIVATE.exists())
        self.get.assert_not_called()

    def test_default_local_and_full_window_maturity(self):
        self.record(NOW-27*H, dated=False)
        self.record(NOW-4*H, y=8)
        first = cycle.run(self.root)
        self.assertEqual(first, cycle.run(self.root))
        self.assertEqual(first["mature"]["n"], 2)
        self.assertEqual(first["mature"]["volumes"]["wn3_mean"]["mae_mm"], 1)
        self.assertEqual(first["in_progress"]["n"], 2)
        self.assertEqual(first["in_progress"]["volumes"]["wn3_mean"]["ge_6mm"]["below_when_wet"], 2)
        self.assertEqual(first["mature"]["wn3_p10_p90"]["coverage"], 1)
        self.assertEqual(first["in_progress"]["wn3_p10_p90"]["coverage"], 0)
        self.assertEqual(first["mature"]["unique_hours"], 1)
        self.assertEqual(first["by_version"][0]["n"], 2)
        self.assertEqual(first["rounds"]["attempts"], 2)
        self.assertIsNone(first["mature"]["uncertainty"]["paired_week_bootstrap_95_mm"])
        self.assertFalse(first["publish_allowed"])
        self.assertFalse((p.PRIVATE/"summary.json").exists())
        self.assertNotIn("IN81680", str(first))
        self.get.assert_not_called()

    def test_unsealed_pending_duplicate_and_missing(self):
        self.record(NOW-96*H, sealed=False)
        self.record(NOW-48*H, dated=False)
        self.record(NOW-48*H)
        self.record(NOW)
        self.obs["IN81680"].clear()
        state = cycle.run(self.root)
        self.assertEqual(state["rounds"]["unsealed"], 1)
        self.assertEqual(state["point_hours"], dict(pilot=6, no_matching_app=0,
                          pending=2, duplicates=2, missing_inmet=1, verified=1))
        self.assertEqual(state["mature"]["n"], 1)
        self.assertFalse(state["mature"]["volumes"])
        self.assertEqual(cycle.run(self.root, allow_capture=True)["capture"], "already_reserved")
        self.get.assert_not_called()

    def test_measurement_revisions_and_summary_refresh(self):
        self.record(NOW-48*H)
        first = cycle.run(self.root, save=True)
        file = p.PRIVATE/"summary.json"
        self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        inode = file.stat().st_ino
        self.assertEqual(cycle.run(self.root, save=True), first)
        self.assertEqual(file.stat().st_ino, inode)
        self.obs["IN81680"].clear()
        self.assertEqual(cycle.run(self.root, save=True)["mature"]["n"], 1)
        self.assertEqual(p.load(file)["mature"]["n"], 1)
        file.unlink()
        file.symlink_to(self.root/"other")
        with self.assertRaises(PermissionError):
            cycle.run(self.root, save=True)
        self.assertFalse((self.root/"other").exists())

    def test_reject_bad_files(self):
        folder = self.record(NOW-48*H)
        edited = p.load(folder/"forecast.json")
        edited["rows"][0]["best"] = 0.99
        (folder/"forecast.json").write_bytes(p.encode(edited))
        with self.assertRaises(ValueError):
            cycle.run(self.root)
        (folder/"forecast.json").chmod(0o644)
        with self.assertRaises(PermissionError):
            cycle.run(self.root)

    def test_long_history_crosses_thirty_day_window(self):
        self.record(NOW-24*61*H, dated=False)
        self.record(NOW-24*31*H)
        self.record(NOW-24*H)
        result = cycle.run(self.root)
        self.assertEqual(self.readings.call_count, 3)
        self.assertEqual(result["point_hours"]["verified"], 6)

    def test_paired_weekly_uncertainty_excludes_incomplete_rounds(self):
        for i in range(cycle.MIN_WEEKS):
            self.record(NOW-timedelta(weeks=i+1), y=(i % 2))
        self.record(NOW-5*H, y=8)
        result = cycle.run(self.root)
        main = result["mature"]["uncertainty"]
        self.assertEqual(main["weeks"], cycle.MIN_WEEKS)
        self.assertEqual(main["paired_week_bootstrap_95_mm"]["wn3_mean"], [1,1])
        self.assertEqual(main["delta_mae_mm"]["wn3_mean"], 1)
        self.assertEqual(main, cycle.run(self.root)["mature"]["uncertainty"])

    def test_capture_requires_budget_fresh_app_and_overlap(self):
        self.assertEqual(cycle.capture(self.root), "quota_unavailable")
        self.patch(p, "check_budget", return_value={})
        self.op.side_effect = None
        self.op.return_value = {}, None
        self.assertEqual(cycle.capture(self.root), "no_recent_app")
        self.op.return_value = {}, {"decision_at": s.iso(NOW-H)}
        self.assertEqual(cycle.capture(self.root), "no_recent_app")
        self.op.return_value = {}, {"decision_at": s.iso(NOW)}
        self.assertEqual(cycle.capture(self.root), "no_valid_inmet")
        self.patch(p, "select", return_value=list(self.sites.values()))
        self.assertEqual(cycle.capture(self.root), "insufficient_overlap")
        self.get.assert_not_called()

    def test_mocked_capture_once(self):
        self.patch(p, "check_budget", return_value={})
        self.patch(p, "select", return_value=list(self.sites.values()))
        freeze = self.patch(p, "freeze", side_effect=lambda root, day: self.record(NOW))
        self.assertEqual(cycle.run(self.root, allow_capture=True)["capture"], "captured")
        self.assertEqual(cycle.run(self.root, allow_capture=True)["capture"], "already_reserved")
        freeze.assert_called_once_with(self.root, NOW.date().isoformat())
        self.get.assert_not_called()

    def test_mocked_fault_retains_reservation(self):
        self.patch(p, "check_budget", return_value={})
        self.patch(p, "select", return_value=list(self.sites.values()))
        def fault(root, day):
            self.record(NOW, sealed=False)
            raise OSError("falha de captação")
        freeze = self.patch(p, "freeze", side_effect=fault)
        with self.assertRaises(OSError):
            cycle.run(self.root, allow_capture=True)
        self.assertEqual(cycle.run(self.root, allow_capture=True)["capture"], "already_reserved")
        freeze.assert_called_once_with(self.root, NOW.date().isoformat())
        self.get.assert_not_called()
