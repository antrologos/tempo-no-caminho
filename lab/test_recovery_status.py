"""Confirmação de lacunas do WeatherNext por local e hora, sem rede."""
from contextlib import ExitStack, redirect_stdout
from datetime import datetime
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect as c, recover, sources as s


class RecoveryStatus(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.points = s.read_panel(s.CEMADEN)[:2]
        self.origin = datetime(2026, 12, 19, 15, tzinfo=s.UTC)
        self.now = self.origin + 2*c.HOUR
        self.source = self.root / "2026/12/19/hindcasts-cemaden-15.json"
        self.hours = [self.origin - i*c.HOUR for i in range(6, 0, -1)]

    def original(self, *, reason="URLError", crossing=False):
        error = {"product": "history", "reason": reason,
                 "points": [p["point_id"] for p in self.points]}
        decision = self.origin.replace(minute=15)
        if crossing:
            error.update(requested_at=s.iso(self.origin.replace(minute=59)), hours=6)
            decision = self.origin.replace(hour=16, minute=1)
        self.manifest = c.save(self.source, "hindcasts", [], [], [error],
                               decision, panel=s.CEMADEN)

    def response(self, hours):
        series = {k: [1.0]*len(hours) for k in s.SUMMARY}
        series["time"] = [t.strftime("%Y-%m-%dT%H:%M") for t in hours]
        return [{"latitude": p["latitude"], "longitude": p["longitude"],
                 "utc_offset_seconds": 0, "hourly": series,
                 "hourly_units": {k: unit for k, (_, unit) in s.SUMMARY.items()}}
                for p in self.points]

    def supplement(self, *, alter=None, panel=s.CEMADEN, digest=None):
        rows = list(s.om_records("history", self.points, self.response(self.hours), self.now))
        if alter:
            alter(rows)
        original = s.digest(self.source.read_bytes())
        request = {"original_manifest_sha256": digest or original,
                   "recovery_for": str(self.source.relative_to(self.root)),
                   "retrieved_at": s.iso(self.now), "records": len(rows)}
        dest = self.source.with_name(f"hindcasts-recovered-{original[:16]}-0-17.json")
        c.save(dest, "hindcasts", rows, [request], [], self.now, panel=panel)

    def check(self):
        return recover.verified_recovery(self.root, [self.manifest], self.now)

    def test_legacy_manifest_and_immutable_capture(self):
        self.original()
        before = self.source.read_bytes()
        self.supplement()
        self.assertEqual(self.check(), 12)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(c.verify(self.source), self.manifest)

    def test_request_before_hour_boundary_keeps_original_interval(self):
        self.original(crossing=True)
        before = self.source.read_bytes()
        # As 9h já existem em outro lote. Essa sobreposição não substitui
        # a conferência completa dos dados recuperados para a rodada atual.
        prior = self.origin - 5*c.HOUR
        previous = list(s.om_records("history", self.points, self.response(self.hours[:1]), prior))
        c.save(self.source.with_name("hindcasts-cemaden-10.json"), "hindcasts",
               previous, [], [], prior, panel=s.CEMADEN)

        def fetch(url):
            self.assertIn("forecast_hours=0", url)
            # Inclui também a hora que entraria se o corte fosse às 16h.
            return self.response(self.hours + [self.origin]), "sha", self.now

        with patch("lab.recover.quota"):
            results = recover.recover(self.root, fetch=fetch, clock=lambda: self.now,
                                      required=[self.manifest])
        self.assertEqual([m["records"] for m in results], [12])
        request = results[0]["requests"][0]
        self.assertEqual(request["sha256"], "sha")
        self.assertEqual(request["original_manifest_sha256"], s.digest(before))
        rows = c.read(next(self.root.rglob("hindcasts-recovered-*.jsonl.gz")))
        self.assertEqual({(r["point_id"], r["valid_at"]) for r in rows},
                         {(p["point_id"], s.iso(t)) for p in self.points for t in self.hours})
        self.assertEqual(self.check(), 12)
        self.assertEqual(self.source.read_bytes(), before)

    def test_missing_hour(self):
        self.original()
        self.supplement(alter=lambda rows: rows.pop())
        with self.assertRaises(ValueError):
            self.check()

    def test_partial_hour(self):
        def partial(rows):
            rows[0]["quality"] = "partial"
            rows[0]["values"]["p50_mm"] = None
        self.original()
        self.supplement(alter=partial)
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_does_not_replace_another_pair(self):
        def duplicate(rows):
            rows[-1] = rows[-2].copy()
        self.original()
        self.supplement(alter=duplicate)
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_site_despite_same_count(self):
        other = s.read_panel(s.CEMADEN)[2]
        self.original()
        self.supplement(alter=lambda rows: rows[-1].update(s.location(other)))
        with self.assertRaises(ValueError):
            self.check()

    def test_unrelated_original_manifest(self):
        self.original()
        self.supplement(digest=s.digest(b"outro manifesto"))
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_panel(self):
        self.original()
        self.supplement(panel=s.STATIONS)
        with self.assertRaises(ValueError):
            self.check()

    def test_throttled_response_cannot_be_excused_by_a_supplement(self):
        self.original(reason="HTTP 429")
        self.supplement()
        with self.assertRaises(ValueError):
            self.check()

    def run_mocked_panel(self, pending, *, other_failure=False):
        ok = dict(records=1, points=1, quality={"ok": 1}, errors=[])

        def collect(root, name, hours, *, panel=s.POINTS, **kwargs):
            if name == "hindcasts" and panel == s.CEMADEN:
                return self.manifest
            return dict(ok, data_type=name)

        with ExitStack() as stack:
            stack.enter_context(redirect_stdout(StringIO()))
            stack.enter_context(patch.object(c, "collect", side_effect=collect))
            for module in ("ghcnh", "ghcnh_fill", "inmet_live", "cemaden"):
                result = dict(ok, data_type=module)
                if other_failure and module == "inmet_live":
                    result["errors"] = [{"reason": "URLError"}]
                stack.enter_context(patch(f"lab.{module}.capture", return_value=result))
            c.run_panel(self.root, pending_history=pending)

    def test_panel_defers_only_retriable_history(self):
        pending = self.root / "pending.json"
        self.original()
        self.run_mocked_panel(pending)
        self.assertEqual(json.loads(pending.read_bytes()), [self.manifest])
        with self.assertRaisesRegex(SystemExit, "INMET"):
            self.run_mocked_panel(pending, other_failure=True)
        self.assertEqual(json.loads(pending.read_bytes()), [self.manifest])

    def test_panel_mixed_transport_and_throttle_still_fails(self):
        pending = self.root / "pending.json"
        self.original()
        # Mesmo com linhas válidas em outro lote, o 429 não pode virar aviso.
        self.manifest.update(records=6, points=1, quality={"ok": 6})
        self.manifest["errors"].append({"product": "history", "reason": "HTTP 429",
                                        "points": [s.read_panel(s.CEMADEN)[2]["point_id"]]})
        with self.assertRaisesRegex(SystemExit, "WeatherNext"):
            self.run_mocked_panel(pending)
        self.assertEqual(json.loads(pending.read_bytes()), [])

    def test_standalone_panel_cannot_defer(self):
        self.original()
        with self.assertRaisesRegex(SystemExit, "WeatherNext"):
            self.run_mocked_panel(None)

    def test_history_hours_cover_scheduler_delay_per_panel(self):
        def window(delay, panel=s.CEMADEN):
            return c.history_hours(self.root, panel, clock=lambda: self.origin + delay*c.HOUR)

        self.assertEqual(window(10), 6)
        rows = list(s.om_records("history", self.points, self.response(self.hours), self.origin))
        c.save(self.source, "hindcasts", rows, [], [], self.origin, panel=s.CEMADEN)
        self.assertEqual(window(2), 6)
        self.assertEqual(window(6), 6)
        self.assertEqual(window(7), 7)
        self.assertEqual(window(10), 10)  # passou da meia-noite UTC
        self.assertEqual(window(10, s.STATIONS), 6)
        self.assertEqual(window(30), 24)
