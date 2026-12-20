"""Ensaio de minutos inteiramente local, com relógios e transportes simulados."""
from contextlib import redirect_stdout
from datetime import timedelta
from http.client import IncompleteRead
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from . import google_check as g
from .google_minutes import fetch as fetch_page

TARGET = g.utc("2027-01-01T00:00:00Z")
NOW = TARGET-35*g.MIN
RUN = "123-1"
KEY = "synthetic-never-log"
SITES = g.google.sites()
COUNTS = dict(hits=1, false_alarms=1, misses=1, correct_negatives=1)


class Clock:
    def __init__(self, now=NOW):
        self.now = now
        self.elapsed = 0

    def sleep(self, seconds):
        assert seconds >= 0
        self.now += timedelta(seconds=seconds)
        self.elapsed += seconds

    def kwargs(self):
        return dict(clock=lambda: self.now, monotonic=lambda: self.elapsed, sleep=self.sleep)


def forecast(wet):
    if wet is None:
        return {"segments": []}
    return dict(segments=[dict(type="RAIN" if wet else "NONE",
                               timeFrame=dict(startTime=g.s.iso(TARGET),
                                              endTime=g.s.iso(TARGET+g.MIN)))])


def bulletin(i, wet):
    site = SITES[i]
    code = site["station_id"]
    wx = "RA" if wet else ""
    return dict(icaoId=code, obsTime=int(TARGET.timestamp()), reportTime=g.s.iso(TARGET),
                receiptTime=g.s.iso(TARGET-10*g.MIN), metarType="METAR", qcField=0,
                lat=site["latitude"], lon=site["longitude"], elev=site["altitude_m"],
                rawOb=f"METAR {code} 010000Z 32007KT 9999 {wx} SCT020 30/24 Q1011",
                wxString=wx)


class GoogleCheckTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)/"checks"
        self.output = self.folder.parent/"output"
        self.clock = Clock()
        # Bloquear os dois transportes mesmo quando o teste espera zero chamadas.
        self.google = self.enterContext(patch.object(g.google, "fetch", side_effect=[
            forecast(wet) for wet in (True, True, False, False, None)]))
        self.metar = self.enterContext(patch.object(g.metar, "fetch", return_value=[
            bulletin(i, i % 2 == 0) for i in range(5)]))

    def entry(self):
        return json.loads(g.reserve(self.folder, NOW, RUN).read_bytes())

    def compare(self, entry=None, key=KEY):
        return g.compare(entry or self.entry(), key, **self.clock.kwargs())

    def command(self, action, **env):
        args = ["google_check", action, "--folder", str(self.folder)]
        settings = dict(GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="1", GITHUB_OUTPUT=str(self.output))
        settings.update(env)
        out = StringIO()
        actual = g.compare

        def simulate(entry, key):
            return actual(entry, key, **self.clock.kwargs())

        with patch.dict(os.environ, settings, clear=True), patch.object(sys, "argv", args), \
             patch.object(g.s, "now", return_value=self.clock.now), \
             patch.object(g, "compare", side_effect=simulate), redirect_stdout(out):
            g.main()
        return out.getvalue()

    def test_plan_no_key_or_disabled_makes_no_reservation(self):
        for inputs, state in (({}, "no_key"), ({"HAS_KEY": "false"}, "no_key"),
                              ({"HAS_KEY": "true", "DISABLED": "true"}, "disabled")):
            self.command("plan", **inputs)
            self.assertTrue(self.output.read_text().endswith(f"mode={state}\nreservation=\n"))
            self.assertEqual(g.summary(self.folder, NOW, state)["status"], state)
        self.assertFalse(list(self.folder.glob("*.json")))
        self.google.assert_not_called()
        self.metar.assert_not_called()

    def test_utc_boundaries_and_duplicate_windows(self):
        path = g.reserve(self.folder, NOW, RUN)
        self.assertEqual(path.name, "2027-01-01-00.json")
        self.assertEqual(json.loads(path.read_bytes())["target"], g.s.iso(TARGET))
        self.assertIsNone(g.reserve(self.folder, NOW, "999-2"))
        self.assertIsNone(g.reserve(self.folder, TARGET+4*g.HOUR, "999-2"))
        following = g.reserve(self.folder, TARGET+5*g.HOUR, "999-3")
        self.assertEqual(following.name, "2027-01-01-01.json")
        self.assertEqual(json.loads(path.read_bytes())["run"], RUN)
        self.assertEqual(g.filename(TARGET-g.HOUR), "2026-12-31-03.json")

    def test_no_key_after_planning_and_expired_or_future_reservation(self):
        entry = self.entry()
        for blank in ("", "  ", None):
            self.assertEqual(self.compare(entry, blank)["status"], "no_key")
        for instant in (NOW-g.MIN, TARGET-19*g.MIN, TARGET+g.HOUR):
            self.clock = Clock(instant)
            self.assertEqual(self.compare(entry)["status"], "expired")
        self.google.assert_not_called()
        self.metar.assert_not_called()

    def test_check_uses_five_calls_once_and_persists_only_totals(self):
        self.command("plan", HAS_KEY="true")
        path, = self.folder.glob("*.json")
        env = dict(RESERVATION=path.name, LAB_GOOGLE_WEATHER_KEY=KEY)
        with self.assertRaises(ValueError):
            self.command("check", GITHUB_RUN_ATTEMPT="2", **env)
        self.google.assert_not_called()
        text = self.command("check", **env)
        self.assertEqual(self.google.call_count, 5)
        self.metar.assert_called_once_with(SITES)
        row = json.loads(path.read_bytes())
        self.assertEqual((row["requests"],row["predicted"],row["paired"]), (5,4,4))
        self.assertEqual(row["status"], "verified")
        self.assertEqual(row["counts"], COUNTS)
        self.assertLessEqual(g.utc(row["frozen"]), TARGET-g.metar.MIN_LEAD)
        self.assertGreaterEqual(g.utc(row["checked"]), TARGET)
        self.assertLess(g.utc(row["checked"])-g.utc(row["began"]), g.TTL)
        self.assertEqual(set(row), {"schema","run","target","reserved","status","began","requests",
                                    "predicted","frozen","paired","checked","counts","availability"})
        report = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual(report["counts"], COUNTS)
        self.assertEqual((report["verified"],report["usable"]), (4,4))
        md = g.markdown(report)
        self.assertIn("Includes data from Google Maps", md)
        self.assertIn("4 comparações", md)
        contents = text + path.read_text() + self.output.read_text() + json.dumps(report) + md
        for token in [KEY,"segments","rawOb","timeFrame","latitude","longitude",
                      *(site["station_id"] for site in SITES)]:
            self.assertNotIn(token, contents)
        with self.assertRaises(ValueError):
            self.command("check", **env)
        self.assertEqual(self.google.call_count, 5)

    def test_availability_uses_each_receipt_without_waiting_for_metar(self):
        def one_segment(site, key, *, failures):
            self.clock.sleep(1.25)
            start = self.clock.now + 15*g.MIN
            return dict(segments=[dict(type="NONE", timeFrame=dict(
                startTime=start.isoformat(), endTime=(start + timedelta(microseconds=1)).isoformat()))])

        self.google.side_effect = one_segment
        row = self.compare()
        self.assertEqual(row["status"], "no_prediction")
        self.assertEqual(row["availability"], dict(valid={"15":5, "30":0, "60":0, "120":0}, failures={}))
        self.assertEqual(self.google.call_count, 5)
        self.metar.assert_not_called()
        (self.folder/g.filename(TARGET)).write_bytes(g.encode(row))
        report = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual(report["verified"], 0)
        self.assertEqual(report["availability"]["requests"], 5)
        doc = g.markdown(report)
        self.assertIn("+15 min | 5 / 5 | 100,0%", doc)
        self.assertIn("+120 min | 0 / 5 | 0,0%", doc)
        self.assertIn("sem taxa de acerto", doc)
        self.assertIn("Includes data from Google Maps", doc)

    def test_diagnostics_aggregate_failed_calls_without_disclosing_payloads(self):
        self.google.side_effect = fetch_page
        errors = [HTTPError(KEY, code, KEY, {"details": KEY}, BytesIO(KEY.encode()))
                  for code in (400, 403, 429, 503)] + [TimeoutError(KEY)]
        with patch.object(g.google, "build_opener") as builder:
            builder.return_value.open.side_effect = errors
            row = self.compare()
            self.assertEqual(builder.return_value.open.call_count, 5)
        self.assertEqual(row["status"], "no_response")
        self.metar.assert_not_called()
        (self.folder/g.filename(TARGET)).write_bytes(g.encode(row))
        report = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual(report["availability"]["failures"],
                         dict(http_400=1, http_403=1, http_429=1, http_5xx=1, network=1))
        doc = g.markdown(report)
        for label in ("HTTP 400", "HTTP 403", "HTTP 429", "HTTP 5xx", "Rede"):
            self.assertIn(label, doc)
        self.assertIn("+30 min | 0 / 5", doc)
        self.assertNotIn(KEY, json.dumps([row, report]) + doc)

    def test_reservation_rejects_extra_fields_invalid_target_or_budget_before_fetch(self):
        row = self.entry()
        path = self.folder/g.filename(TARGET)
        for changes in (dict(segments=[]), dict(target=g.s.iso(TARGET+g.MIN)),
                        dict(reserved=g.s.iso(TARGET-19*g.MIN)), dict(predicted=1),
                        dict(requests=1), dict(paired=1), dict(schema=2)):
            with self.subTest(changes=changes):
                path.write_bytes(g.encode(dict(row, **changes)))
                with self.assertRaises(ValueError):
                    self.command("check", RESERVATION=path.name, LAB_GOOGLE_WEATHER_KEY=KEY)
        self.google.assert_not_called()
        self.metar.assert_not_called()

    def test_missing_responses_predictions_and_single_forecast(self):
        entry = self.entry()
        for kind,payloads,n in (("no_response", [None]*5, 0),
                                ("no_prediction", [forecast(None)]*5, 0),
                                ("insufficient", [forecast(False)]+[None]*4, 1)):
            self.clock = Clock()
            self.google.side_effect = payloads
            row = self.compare(entry)
            self.assertEqual((row["status"], row["predicted"], row["requests"]), (kind, n, 5))
            self.assertNotIn("counts", row)
        self.metar.assert_not_called()

    def test_duplicate_and_missing_metars_do_not_look_dry(self):
        dup = bulletin(1, True)
        self.metar.return_value = [bulletin(0, True), dup, dup, bulletin(4, False)]
        row = self.compare()
        self.assertEqual((row["status"],row["paired"]), ("insufficient",1))
        self.assertNotIn("counts", row)
        (self.folder/g.filename(TARGET)).write_bytes(g.encode(row))
        report = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual((report["usable"],report["verified"]), (1,0))
        self.assertFalse(any(report["counts"].values()))
        self.assertIn("sem taxa de acerto", g.markdown(report))

    def test_metar_timeout_does_not_become_a_score(self):
        self.metar.side_effect = TimeoutError("synthetic")
        row = self.compare()
        self.assertEqual((row["status"],row["paired"]), ("no_metar",0))
        self.assertNotIn("counts",row)
        self.assertEqual(self.metar.call_count,1)

    def test_truncated_metar_response_is_not_a_dry_observation(self):
        self.metar.side_effect = IncompleteRead(b"synthetic-partial")
        row = self.compare()
        self.assertEqual(row["status"], "no_metar")
        self.assertNotIn("synthetic-partial", json.dumps(row))
        self.assertNotIn("counts",row)

    def test_api_too_late_does_not_repeat_or_measure(self):
        def slow(site, key, *, failures):
            self.clock.sleep(13*60)
            return forecast(True)
        self.google.side_effect = slow
        row = self.compare()
        self.assertEqual((row["status"],row["requests"]), ("expired",1))
        self.assertEqual(row["availability"]["failures"], {"late": 1})
        self.assertFalse(any(row["availability"]["valid"].values()))
        self.assertNotIn("counts",row)
        self.metar.assert_not_called()

    def test_monotonic_expiration_even_if_wall_clock_looks_valid(self):
        def fetch(sites):
            self.clock.elapsed += g.TTL.total_seconds()
            return [bulletin(i,True) for i in range(5)]
        self.metar.side_effect = fetch
        row = self.compare()
        self.assertEqual(row["status"],"expired")
        self.assertNotIn("counts",row)
        self.assertEqual(row["paired"],0)

    def test_interrupted_and_age_limit(self):
        self.assertEqual(g.summary(self.folder, NOW, "enabled")["status"],"not_run")
        self.entry()
        self.assertEqual(g.summary(self.folder, NOW, "enabled")["status"],"reserved")
        self.assertEqual(g.summary(self.folder, TARGET+g.HOUR, "enabled")["status"],"interrupted")
        self.assertEqual(g.summary(self.folder, TARGET+30*24*g.HOUR, "enabled")["windows"],0)

    def test_summary_aggregates_each_window_once_and_drops_old_results(self):
        def mixed(site, key, *, failures):
            i = SITES.index(site)
            if i == 4:
                failures["http_429"] = 1
                return None
            return dict(segments=[dict(type="RAIN" if i < 2 else "NONE", timeFrame=dict(
                startTime=g.s.iso(TARGET-g.HOUR), endTime=g.s.iso(TARGET+2*g.HOUR)))])

        self.google.side_effect = mixed
        row = self.compare()
        for days in (0, 1, 30):
            copy = dict(row, run=f"{123+days}-1")
            for name in ("target", "reserved", "began", "frozen", "checked"):
                copy[name] = g.s.iso(g.utc(row[name])-days*24*g.HOUR)
            path = self.folder/g.filename(g.utc(copy["target"]))
            path.write_bytes(g.encode(copy))
        report = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual(report["windows"], 2)
        self.assertEqual((report["requests"],report["predicted"],report["verified"]), (10,8,8))
        self.assertEqual(report["counts"], {k:2 for k in g.RESULTS})
        self.assertEqual(report["availability"]["valid"], {"15":8, "30":8, "60":8, "120":8})
        self.assertEqual(report["availability"]["failures"], {"http_429":2})
        self.assertIn("+120 min | 8 / 10 | 80,0%", g.markdown(report))
        self.assertEqual(report["target"], row["target"])
        disabled = g.summary(self.folder, self.clock.now, "disabled")
        self.assertEqual(disabled["status"], "disabled")
        self.assertEqual(disabled["last_attempt"], "verified")
        self.assertEqual(disabled["counts"], report["counts"])

    def test_old_records_are_scored_but_excluded_from_availability(self):
        row = self.compare()
        old = dict(row)
        del old["availability"]
        for name in ("target", "reserved", "began", "frozen", "checked"):
            old[name] = g.s.iso(g.utc(row[name])-24*g.HOUR)
        (self.folder/g.filename(g.utc(old["target"]))).write_bytes(g.encode(old))
        legacy = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual(legacy["counts"], COUNTS)
        self.assertEqual(legacy["availability"]["requests"], 0)
        del legacy["availability"]
        self.assertIn("4 comparações", g.markdown(legacy))
        (self.folder/g.filename(TARGET)).write_bytes(g.encode(row))
        both = g.summary(self.folder, self.clock.now, "enabled")
        self.assertEqual((both["requests"], both["verified"], both["availability"]["requests"]),
                         (10, 8, 5))

    def test_summary_rejects_unknown_or_impossible_diagnostics(self):
        row = self.compare()
        block = row["availability"]
        path = self.folder/g.filename(TARGET)
        for bad in (None, dict(block, details=KEY), dict(block, failures={KEY: 1}),
                    dict(block, failures={"network": True}), dict(block, failures={"network": 2}),
                    dict(block, failures={"network": 1}, valid={**block["valid"], "15":5}),
                    dict(block, valid={"15": 0}), dict(block, valid={**block["valid"], "30":False})):
            path.write_bytes(g.encode(dict(row, availability=bad)))
            with self.assertRaises(ValueError) as error:
                g.summary(self.folder, self.clock.now, "enabled")
            self.assertNotIn(KEY, str(error.exception))

    def test_expiry_during_read_by_wall_clock_alone(self):
        def stalled(sites):
            self.clock.now += g.TTL
            return [bulletin(i,False) for i in range(5)]
        self.metar.side_effect = stalled
        row = self.compare()
        self.assertEqual(row["status"], "expired")
        self.assertNotIn("counts", row)

    def test_every_minute_stays_within_lead_and_daily_window_budget(self):
        reservations = []
        for minute in range(24*60):
            now = TARGET+minute*g.MIN
            path = g.reserve(self.folder, now, RUN)
            if path:
                target = g.utc(json.loads(path.read_bytes())["target"])
                self.assertGreaterEqual(target-now, 23*g.MIN)
                self.assertLessEqual(target-now, 83*g.MIN)
                if target.date() == TARGET.date():
                    reservations.append(path.name)
        self.assertEqual(len(reservations), 4)
        self.assertEqual(len(set(reservations)), 4)
        self.google.assert_not_called()
        self.metar.assert_not_called()

    def test_summary_rejects_bad_clock_counts_and_over_budget(self):
        row = self.compare()
        path = self.folder/g.filename(TARGET)
        for changes in (dict(requests=6), dict(requests=5.), dict(predicted=4.),
                        dict(paired=4.), dict(paired=3), dict(counts=dict(COUNTS,hits=True)),
                        dict(frozen=g.s.iso(TARGET-19*g.MIN)),dict(checked=g.s.iso(TARGET-g.MIN)),
                        dict(checked=g.s.iso(g.utc(row["began"])+g.TTL))):
            with self.subTest(changes=changes):
                path.write_bytes(g.encode(dict(row,**changes)))
                with self.assertRaises(ValueError):
                    g.summary(self.folder, TARGET+g.HOUR, "enabled")
