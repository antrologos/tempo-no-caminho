"""Sequências sintéticas de recibos por bloco e históricos públicos atrasados."""
from datetime import timedelta
import json
from unittest import TestCase
from unittest.mock import patch

from . import collect, operational as op, sources as s, test_extremes as fixtures
from . import wn_commit, wn_verified as wn

END, H = fixtures.END, fixtures.H
DECISION = END-3*H


def history(panel=s.STATIONS, received=END+H, end=END):
    rows = []
    for site in s.read_panel(panel)[:10]:
        values = dict(zip(wn_commit.FIELDS, (6., 0., .1, .2, 3., 12., 25., 18.), strict=True))
        rows.append(dict(site, source="open-meteo", model=s.WN3, kind="hindcast", quality="ok",
                         valid_at=s.iso(end), interval_start=s.iso(end-H), duration_minutes=60,
                         retrieved_at=s.iso(received), issued_at=None, grid_lat=site["latitude"],
                         grid_lon=site["longitude"], values=values))
    return rows


class ReceiptTests(TestCase):
    def setUp(self):
        self.fx = fixtures.ExtremeTests()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.sig = wn_commit.digest(history())
        self.assertIsNotNone(self.sig)

    def record(self, signature, received=DECISION, decision=None, panel=s.STATIONS, j=1, url=None):
        url = url or s.url_for("history", s.read_panel(panel)[:10], 6).replace("forecast_hours=0", "forecast_hours=10")
        receipts = [None]*6
        receipts[j] = signature
        req = dict(url=url, retrieved_at=s.iso(received), wn3_receipts=receipts)
        suffix = "gauges" if panel == s.STATIONS else "cemaden"
        collect.save(self.fx.data/f"hindcasts-{suffix}-{received:%H}.json", "hindcasts",
                     [], [req], [], decision or received, panel=panel)

    def archive(self, rows=None, delay=H, panel=s.STATIONS):
        rows = rows if rows is not None else history(panel=panel, received=END+delay)
        collect.save(self.fx.data/f"hindcasts-past-{delay.seconds}.json", "hindcasts",
                     rows, [], [], END+delay, panel=panel)

    def apps(self):
        self.fx.snapshot(0)
        self.fx.observe(6)

    def report(self, cut=END+H+H/2):
        with patch.object(op, "snapshot", side_effect=AssertionError), \
             patch.object(op, "run_js", side_effect=AssertionError):
            result = wn.report(self.fx.data, cut)
        body = json.dumps(result, allow_nan=False)
        self.assertEqual(result["status"], "forward_receipts_only")
        self.assertFalse(result["publish_allowed"])
        self.assertNotIn(self.sig, body)
        self.assertNotIn("brier", body)
        return result

    def test_all_ten_verified_one_observation(self):
        self.apps()
        self.record(self.sig)
        self.archive(list(reversed(history())))
        result = self.report()
        self.assertEqual(result["blocks"]["verified"], 1)
        self.assertEqual(result["common_n"], 1)
        self.assertEqual(result["channels"], {"INMET": 1})
        self.assertEqual(result["events"], {"rain": 1, "heavy": 1})
        self.assertEqual(result["scores"]["wn3_p50"]["mae"], 5.8)
        self.assertEqual(result["scores"]["wn3_mean"]["heavy"]["hits"], 1)
        self.assertEqual(result["scores"]["point"]["heavy"]["misses"], 1)
        self.assertEqual(result["scores"]["path"]["mae"], 5.5)
        text = wn.markdown(result)
        self.assertIn("forte risco de viés", text)
        self.assertIn("não comprova", text)

    def test_third_party_change_invalidates_entire_block(self):
        self.apps()
        self.record(self.sig)
        bad = history()
        bad[-1]["values"]["temperature_c"] += .1
        self.archive(bad)
        self.archive(delay=2*H)  # uma revisão coincidente não pode substituir o primeiro retorno
        result = self.report(END+3*H)
        self.assertEqual(result["blocks"]["changed"], 1)
        self.assertEqual(result["blocks"]["verified"], 0)
        self.assertEqual(result["events_outside_common"]["heavy"], 1)
        self.assertEqual(result["common_n"], 0)
        self.assertIsNone(result["scores"]["wn3_p50"]["mae"])

    def test_partial_blocks_cannot_be_merged_or_replaced(self):
        self.record(self.sig)
        self.archive(history()[:9])
        self.archive(history(received=END+2*H)[9:], delay=2*H)
        self.archive(delay=3*H)
        result = self.report(END+4*H)
        self.assertEqual(result["blocks"]["incomplete"], 1)
        self.assertEqual(result["blocks"]["verified"], 0)

    def test_wait_then_no_history_and_too_early_history(self):
        self.record(self.sig)
        self.archive(history(received=END+H/2), delay=H/2)
        pending = self.report(END+H)
        self.assertEqual(pending["blocks"]["pending"], 1)
        self.assertEqual(pending["blocks"]["mature_receipts"], 0)
        report = self.report()
        self.assertEqual(report["blocks"]["missing_history"], 1)
        self.assertEqual(report["blocks"]["awaiting_history"], 1)
        self.assertIn("à espera", wn.markdown(report))

    def test_missing_history_distinguishes_lag_gap_and_regular_window(self):
        self.record(self.sig)
        self.archive(panel=s.CEMADEN)
        # Um painel diferente já alcançou a hora. O do recibo ainda não.
        def breakdown(cut):
            b = self.report(cut)["blocks"]
            missing = tuple(b[k] for k in ("awaiting_history", "history_gap", "outside_lookback"))
            self.assertEqual(sum(missing), b["missing_history"])
            self.assertEqual(b["verified"], 0)
            return missing

        self.assertEqual(breakdown(END+2*H), (1, 0, 0))
        # O mesmo painel agora contém um horário posterior ao que falta.
        self.archive(history(received=END+2*H, end=END+H), delay=2*H)
        self.assertEqual(breakdown(END+3*H), (0, 1, 0))
        self.assertEqual(breakdown(END+24*H+H/2), (0, 1, 0))
        self.assertEqual(breakdown(END+25*H), (0, 0, 1))

    def test_missing_receipt_and_historical_alone_never_verify(self):
        self.archive()
        self.assertEqual(self.report()["blocks"]["attempts"], 0)
        self.record(None)
        result = self.report()
        self.assertEqual(result["blocks"]["missing_receipt"], 6)
        self.assertEqual(result["blocks"]["verified"], 0)

    def test_past_deadline_never_verifies_or_replaces_valid_receipt(self):
        self.record(self.sig, decision=END-H)
        self.archive()
        result = self.report()
        self.assertGreaterEqual(result["counts"]["late"], 1)
        self.assertEqual(result["blocks"]["verified"], 0)
        self.assertEqual(result["blocks"]["issued"], 0)

    def test_latest_receipt_chosen_even_when_earlier_matches(self):
        self.record(self.sig, received=DECISION-H, j=2)
        self.record("a"*64)
        self.archive()
        result = self.report()
        self.assertEqual(result["blocks"]["changed"], 1)
        self.assertGreater(result["counts"]["superseded"], 0)

    def test_noncontemporary_apps_excluded(self):
        self.record(self.sig)
        self.archive()
        self.fx.snapshot(0, ahead=2)
        self.fx.observe(0)
        old = self.report()
        self.assertEqual(old["common_n"], 0)
        self.assertEqual(old["verified_measured"], 1)
        self.assertEqual(old["measured_without_both_apps"], 1)
        self.fx.snapshot(0, ahead=3)
        self.assertEqual(self.report()["common_n"], 1)

    def test_panel_and_slot_are_part_of_identity(self):
        self.record(self.sig, panel=s.CEMADEN)
        self.archive()
        self.assertEqual(self.report()["blocks"]["missing_history"], 1)
        self.archive(panel=s.CEMADEN, delay=2*H)
        self.assertEqual(self.report(END+3*H)["blocks"]["changed"], 1)

    def test_bad_source_and_cutoff(self):
        self.record(self.sig, url="https://example.invalid")
        with self.assertRaises(ValueError):
            self.report()
        with self.assertRaises(ValueError):
            self.report(END.replace(tzinfo=None))

    def test_window_and_hard_stop(self):
        self.record(self.sig)
        self.archive()
        self.assertEqual(self.report(END+timedelta(days=31))["blocks"]["attempts"], 0)
        self.record(self.sig, received=wn.LOCK-H)
        result = self.report(wn.LOCK+timedelta(days=1))
        self.assertEqual(result["as_of"], s.iso(wn.LOCK))
        self.assertEqual(result["blocks"]["issued"], 0)
