"""Recibos WeatherNext 3. Respostas sintéticas, sem rede ou credenciais."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import gzip
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from . import collect as c, sources as s, wn_commit as w, wn_verified
from .science.archive import read_batch

HOUR = timedelta(hours=1)
NOW = datetime(2026, 12, 31, 23, 58, tzinfo=s.UTC)
BASE = NOW.replace(minute=0)
MARKER = 37.123456789


def response(points, future=10):
    times = [(BASE + i*HOUR).strftime("%Y-%m-%dT%H:00") for i in range(-6, future)]
    result = []
    for i, p in enumerate(points):
        hourly, units = {"time": list(times)}, {"time": "iso8601"}
        for name, (_, unit) in s.SUMMARY.items():
            units[name] = unit
            value = (25.0 if unit == "°C" else .1)
            hourly[name] = [value]*len(times)
        hourly["temperature_2m"][6:] = [MARKER]*future
        result.append(dict(location_id=i, latitude=p["latitude"], longitude=p["longitude"],
                           utc_offset_seconds=0, hourly=hourly, hourly_units=units))
    return result


def historical(points, data, end):
    return [r for r in s.om_records("history", points, data, NOW + 10*HOUR) if r["valid_at"] == s.iso(end)]


class SignatureTests(TestCase):
    def setUp(self):
        self.points = s.stations()[:10]
        self.data = response(self.points)
        self.rows = historical(self.points, self.data, BASE + 2*HOUR)

    def test_reproduces_only_the_complete_block_by_hour_not_position(self):
        for panel in (s.STATIONS, s.CEMADEN):
            pts = s.read_panel(panel)[-10:]
            data = response(pts)
            saved = w.receipts(pts, data, NOW)
            self.assertEqual(len(saved), 6)
            self.assertEqual(len(set(saved)), 6)
            for i, signature in enumerate(saved):
                self.assertRegex(signature, r"^[0-9a-f]{64}$")
                rows = historical(pts, data, BASE + (i+2)*HOUR)
                self.assertEqual(w.digest(reversed(rows)), signature)
                for row in rows:
                    row["decision_at"] = s.iso(NOW + 11*HOUR)
                self.assertEqual(w.digest(rows), signature)
            self.assertNotIn(w.digest(historical(pts, data, BASE + HOUR)), saved)
            self.assertNotIn(w.digest(historical(pts, data, BASE + 8*HOUR)), saved)

    def test_receipt_survives_historical_round_trip(self):
        expected = w.receipts(self.points, self.data, NOW)[0]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "hindcasts-gauges-10.json"
            decision = NOW + 11*HOUR
            manifest = c.save(path, "hindcasts", self.rows, [], [], decision, panel=s.STATIONS)
            archive = (decision, path.with_suffix(".jsonl.gz"), manifest)
            self.assertEqual(w.digest(read_batch(archive, Counter())), expected)

    def test_change_any_field_or_grid(self):
        before = w.digest(self.rows)
        self.assertIsNotNone(before)
        for name in self.rows[0]["values"]:
            with self.subTest(field=name):
                changed = deepcopy(self.rows)
                changed[3]["values"][name] += .01
                self.assertNotEqual(w.digest(changed), before)
        self.rows[8]["grid_lon"] += .01
        self.assertNotEqual(w.digest(self.rows), before)
        self.assertIsNotNone(w.digest(self.rows))

    def test_missing_duplicate_invalid_metadata_and_wrong_block(self):
        self.assertIsNone(w.digest(self.rows[:-1]))
        self.assertIsNone(w.digest(self.rows + self.rows[:1]))
        self.assertIsNone(w.digest(self.rows[1:] + self.rows[1:2]))
        for points in (s.stations()[1:11], s.read_panel(s.CEMADEN)[:10]):
            other = historical(points, response(points), BASE + 2*HOUR)
            self.assertIsNone(w.digest(self.rows[:9] + other[9:]))
        for field, value in (("point_id", "unknown"), ("model", "best_match"), ("source", "other"),
                             ("kind", "forecast"), ("quality", "partial"), ("latitude", 10),
                             ("grid_lat", 72), ("grid_lon", float("nan")), ("region", "other"),
                             ("valid_at", s.iso(BASE + 3*HOUR)), ("duration_minutes", 59),
                             ("interval_start", s.iso(BASE)), ("retrieved_at", s.iso(BASE + 2*HOUR)),
                             ("retrieved_at", s.iso(NOW + 12*HOUR)),
                             ("decision_at", s.iso(BASE)), ("issued_at", s.iso(BASE))):
            with self.subTest(field=field):
                changed = deepcopy(self.rows)
                changed[4][field] = value
                self.assertIsNone(w.digest(changed))
        for field, value in (("p10_mm", .2), ("p90_mm", None), ("precipitation_mm", -.01),
                             ("temperature_c", True), ("dew_point_c", float("inf"))):
            changed = deepcopy(self.rows)
            changed[5]["values"][field] = value
            self.assertIsNone(w.digest(changed))

    def test_missing_value_affects_one_slot(self):
        original = w.receipts(self.points, self.data, NOW)
        for field, value in (("precipitation", None), ("dew_point_2m", "bad"), ("precipitation_p90", .01)):
            data = deepcopy(self.data)
            data[1]["hourly"][field][9] = value
            self.assertEqual(w.receipts(self.points, data, NOW), [original[0], None, *original[2:]])
        self.assertEqual(w.receipts(self.points, response(self.points, 3), NOW), [original[0]] + [None]*5)
        self.assertEqual(w.receipts(self.points, response(self.points, 0), NOW), [None]*6)

    def test_units_order_grid_and_time(self):
        self.assertEqual(w.receipts(self.points, self.data[::-1], NOW), [None]*6)
        for field, value in (("temperature_2m", "°F"), ("precipitation", "inch"), ("time", "unixtime")):
            data = deepcopy(self.data)
            data[2]["hourly_units"][field] = value
            self.assertEqual(w.receipts(self.points, data, NOW), [None]*6)
        for field, value in (("utc_offset_seconds", 3600), ("location_id", 9), ("latitude", 40)):
            data = deepcopy(self.data)
            data[1][field] = value
            self.assertEqual(w.receipts(self.points, data, NOW), [None]*6)
        for value in ("2027-01-01T01:01", "2027-01-01T01:00+01:00", "2027-01-01T02:00"):
            data = deepcopy(self.data)
            data[0]["hourly"]["time"][8] = value
            self.assertEqual(w.receipts(self.points, data, NOW), [None]*6)

    def test_midnight_reception_and_decision_cutoffs(self):
        self.assertEqual(w.receipts(self.points, self.data, NOW.replace(tzinfo=None)), [None]*6)
        at = BASE + HOUR
        saved = w.receipts(self.points, self.data, at)
        self.assertEqual(saved[0], w.digest(historical(self.points, self.data, BASE + 3*HOUR)))
        request = {"retrieved_at": s.iso(at), "wn3_receipts": saved[:]}
        w.finalize([request], at + HOUR)
        self.assertEqual(request["wn3_receipts"], [None, *saved[1:]])
        w.finalize([request], at + 6*HOUR)
        self.assertEqual(request["wn3_receipts"], [None]*6)


class CollectorTests(TestCase):
    def collect(self, panel, enabled, *, corrupt=False, decision=NOW):
        points = s.read_panel(panel)
        batches = [points[i:i+10] for i in range(0, len(points), 10)]
        expected = enabled and panel in (s.STATIONS, s.CEMADEN)
        requests = []

        def fetch(url):
            batch = batches[len(requests)]
            old = s.url_for("history", batch, 6)
            self.assertEqual(url, old.replace("forecast_hours=0", "forecast_hours=10") if expected else old)
            result = response(batch, 10 if expected else 0)
            if corrupt:
                result[0]["hourly"]["time"][-1] = "inválido"
                result[1]["hourly"]["temperature_2m"].pop()
            requests.append(url)
            return result, s.digest(c.encode(result)), NOW

        with TemporaryDirectory() as tmp, patch.dict(os.environ, {"LAB_WN_RECEIPTS": str(int(enabled))}), \
                patch.object(c, "quota") as quota:
            root = Path(tmp)
            info = c.collect(root, "hindcasts", 6, fetch=fetch, clock=lambda: decision, panel=panel)
            data = next(root.rglob("*.jsonl.gz"))
            payload = gzip.decompress(data.read_bytes())
            self.assertNotIn(str(MARKER).encode(), payload + c.encode(info))
            self.assertEqual(info["errors"], [])
            self.assertEqual(len(requests), len(batches))
            self.assertEqual(quota.call_count, len(batches))
            self.assertEqual(sum(call.args[1] for call in quota.call_args_list), len(batches) * c.COST["history"])
            self.assertEqual(info["records"], len(points)*6)
            self.assertEqual(len(info["requests"]), len(batches))
            for row in c.read(data):
                self.assertLessEqual(row["valid_at"], s.iso(NOW-HOUR))
                self.assertNotIn("wn3_receipts", row)
            for record in info["requests"]:
                self.assertEqual("wn3_receipts" in record, expected)
                if expected:
                    self.assertEqual(len(record["wn3_receipts"]), 6)
            return info, payload

    def test_same_history_and_request_count_no_future_values(self):
        for panel in (s.STATIONS, s.CEMADEN):
            _, old = self.collect(panel, False)
            info, new = self.collect(panel, True)
            self.assertEqual(new, old)
            for request in info["requests"]:
                for signature in request["wn3_receipts"]:
                    self.assertRegex(signature, r"^[0-9a-f]{64}$")
            broken, past = self.collect(panel, True, corrupt=True)
            self.assertEqual(past, old)
            self.assertTrue(all(r["wn3_receipts"] == [None]*6 for r in broken["requests"]))

    def test_only_station_panels_and_no_retroactive_window(self):
        for panel in (s.POINTS, s.EXTRA):
            self.collect(panel, True)
        info, _ = self.collect(s.STATIONS, True, decision=BASE+HOUR)
        for request in info["requests"]:
            first, *rest = request["wn3_receipts"]
            self.assertIsNone(first)
            self.assertTrue(all(rest))
        self.assertIn("forecast_hours=0", s.url_for("history", s.stations()[:10], 6))


class ReceiptRetryTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.calls = []
        self.points = s.read_panel(s.CEMADEN)

    def capture(self, failures, *, enabled=True, later=NOW):
        groups = {}
        for i in range(0, len(self.points), 10):
            group = self.points[i:i+10]
            url = s.url_for("history", group, 6)
            groups[url.replace("forecast_hours=0", "forecast_hours=10") if enabled else url] = group

        def clock():
            return later if self.calls else NOW

        def fetch(url):
            self.calls.append(url)
            code = failures.get(len(self.calls))
            if code == "transport":
                raise URLError("rede")
            if code:
                raise HTTPError(url, code, "erro", {}, None)
            return response(groups[url], 10 if enabled else 0), "sha", clock()

        with patch.dict(os.environ, {"LAB_WN_RECEIPTS": str(int(enabled))}), \
                patch.object(s, "now", side_effect=clock), patch.object(c.time, "sleep"):
            return c.collect(self.root, "hindcasts", 6, fetch=fetch, clock=clock, panel=s.CEMADEN)

    def test_retry_is_charged_and_issues_only_at_actual_receipt_across_midnight(self):
        midnight = BASE+HOUR
        info = self.capture({1: "transport"}, later=midnight)
        self.assertFalse(info["errors"])
        self.assertEqual(len(self.calls), 5)
        self.assertEqual(self.calls[0], self.calls[1])
        ledger = [json.loads(path.read_bytes()) for path in sorted(self.root.rglob("quota.json"))]
        self.assertEqual([sum(x["cost"] for x in day) for day in ledger], [10, 40])
        self.assertEqual(info["decision_at"], s.iso(midnight))
        retry = info["requests"][0]
        self.assertEqual(retry["retry_after"], "URLError")
        self.assertEqual(retry["retrieved_at"], s.iso(midnight))
        self.assertEqual(retry["wn3_receipts"], w.receipts(self.points[:10], response(self.points[:10]), midnight))
        self.assertTrue(all(all(r["wn3_receipts"]) for r in info["requests"]))
        self.assertNotIn(str(MARKER).encode(), c.encode(info))

    def test_only_one_retry_per_panel_even_if_it_fails(self):
        info = self.capture({1: 503, 2: "transport", 3: "transport"})
        self.assertEqual(len(self.calls), 5)
        self.assertEqual(len(info["requests"]), 2)
        first, second = info["errors"]
        self.assertEqual((first["retry_after"], first["reason"]), ("HTTP 503", "URLError"))
        self.assertNotIn("retry_after", second)
        self.assertEqual(first["requested_at"], s.iso(NOW))
        result = wn_verified.report(self.root, NOW+HOUR)
        self.assertEqual(result["counts"]["wn3_failed_requests"], 2)
        self.assertEqual(result["counts"]["wn3_failed_retries"], 1)
        self.assertEqual(result["blocks"]["issued"], 12)
        self.assertEqual(result["blocks"]["missing_receipt"], 0)
        self.assertIn("falhas finais (2", wn_verified.markdown(result))

    def test_successful_retry_counts_the_response_once(self):
        self.capture({1: 503})
        result = wn_verified.report(self.root, NOW+HOUR)
        self.assertEqual(result["counts"]["wn3_successful_retries"], 1)
        self.assertEqual(result["blocks"]["issued"], 24)
        self.assertFalse(result["blocks"]["ready"])
        self.assertNotIn("wn3_failed_requests", result["counts"])

    def test_retry_reserves_remaining_blocks_across_panels_and_quota_windows(self):
        # A primeira consulta INMET já foi debitada. Repeti-la exige
        # cinco blocos do INMET e ainda quatro do Cemaden.
        for age, cap in ((HOUR/2, 4700), (23*HOUR, c.BUDGET)):
            now = BASE+HOUR
            path = self.root/(now-age).strftime("%Y/%m/%d/quota.json")
            for remaining, expected in ((90, True), (89, False)):
                c.atomic(path, c.encode([dict(time=(now-age).timestamp(), cost=cap-remaining)]))
                self.assertEqual(c.retry_room(self.root, now, s.STATIONS, "history", 0), expected)

    def test_does_not_take_quota_from_later_groups(self):
        path = self.root/NOW.strftime("%Y/%m/%d/quota.json")
        c.atomic(path, c.encode([dict(time=(NOW-2*HOUR).timestamp(), cost=c.BUDGET-40)]))
        info = self.capture({1: "transport"})
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(len(info["requests"]), 3)
        self.assertEqual(sum(x["cost"] for x in json.loads(path.read_bytes())), c.BUDGET)
        self.assertNotIn("retry_after", info["errors"][0])

    def test_next_window_covers_first_block_after_midnight_crossing(self):
        midnight = BASE+HOUR
        rows = []
        for index, received in ((0, NOW), (10, midnight)):
            group = self.points[index:index+10]
            rows.extend(s.om_records("history", group, response(group), received))
        path = self.root/NOW.strftime("%Y/%m/%d/hindcasts-cemaden-%H.json")
        c.save(path, "hindcasts", rows, [], [], midnight, panel=s.CEMADEN)
        # O primeiro bloco só alcançou as 22h e o segundo chegou às 23h.
        # Às 06h precisamos de sete horas de histórico para incluir as 23h.
        self.assertEqual(c.history_hours(self.root, s.CEMADEN, lambda: midnight+6*HOUR), 7)

    def test_historical_only_keeps_supplement_policy(self):
        info = self.capture({1: "transport"}, enabled=False)
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(len(info["errors"]), 1)
        self.assertFalse(any("wn3_receipts" in r for r in info["requests"]))

    def test_access_or_quota_stops_panel_without_retry(self):
        for status in (401, 403, 429):
            with self.subTest(status=status), TemporaryDirectory() as tmp:
                self.root = Path(tmp)
                self.calls.clear()
                info = self.capture({1: status})
                self.assertEqual(len(self.calls), 1)
                self.assertEqual(info["errors"][0]["reason"], f"HTTP {status}")
                self.assertFalse(info["requests"])
