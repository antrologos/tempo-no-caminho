"""Testes de prazo, disponibilidade e integração sem acesso à rede."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from . import nowcast, short_storm as model, short_storm_replay as replay
from .science.archive import utc

M = model.MIN
START = utc("2026-12-19T16:00:00Z")
DECISION = START - 6*M
POINT = next(iter(nowcast.shadow.SITES))


def image(rates, flow=(None, None)):
    return dict(rates=rates, motion={"60": flow[0], "120": flow[1]}, persistence={"60": rates[-1]},
                status={k: "ok" if v is not None else "weak_signal"
                        for k, v in zip(("60", "120"), flow)})


def source(age=5):
    return dict(status="received", ends=[(DECISION - (age + i)*M).isoformat() for i in (20, 10, 0)])


class SignalTests(unittest.TestCase):
    def test_never_use_a_two_hour_sum_for_hour_two(self):
        def both(first, whole):
            row = dict(goes=image([1, 2, 7], [first, whole]))
            return [model.forecast(row, h, ["goes"]) for h in (1, 2)]
        a, b = both(4, 9)
        self.assertEqual((a["mm"], b["mm"]), (4, 5))
        self.assertFalse(a["alarm"] or b["alarm"])
        a, b = both(6, 12)
        self.assertTrue(a["alarm"] and b["alarm"])
        self.assertFalse(b["without_motion"])
        for pair in ((4, None), (None, 12), (10, 7)):
            _, b = both(*pair)
            self.assertEqual((b["mm"], b["method"]), (2, "goes_recent"))
            self.assertTrue(b["persistence"])

    def test_quality_mask_incomplete_centres_and_invalid_motion(self):
        for rates in ([7, 9, None], [6, None, 9], [6, 8, float("nan")], [0, 6, 501]):
            result = model.forecast({"goes": image(rates)}, 1, ["goes"])
            self.assertIsNone(result["alarm"])
        bad = image([1, 0, 1], (8, 16))
        bad["status"]["60"] = "failed_validation"
        for h in (1, 2):
            self.assertFalse(model.forecast({"goes": bad}, h, ["goes"])["alarm"])
        bad["persistence"]["60"] = None
        self.assertIsNone(model.forecast({"goes": bad}, 1, ["goes"])["alarm"])

    def test_radar_requires_timely_source_and_matching_capture_cadence(self):
        row = dict(goes=image([0, 1, 2], (1, 3)), radar=image([8, 8, 8], (8, 16)))
        meta = dict(goes=source(), glm=dict(status="disabled"), blu=dict(rows={}))
        def prediction(radar):
            result = model.issue(dict(meta, radar=radar), {"A": row}, DECISION)
            return result["rows"]["A"]["1"]
        good = prediction(source())
        self.assertEqual(good["method"], "radar_motion")
        self.assertTrue(good["alarm"])
        self.assertFalse(good["without_radar"])
        irregular = source()
        irregular["ends"][0] = (DECISION - 24*M).isoformat()
        for radar in (irregular, source(21), source(-1), dict(status="disabled")):
            result = prediction(radar)
            self.assertEqual(result["method"], "goes_motion")
            self.assertNotIn("without_radar", result)

    def test_late_or_partial_lightning_and_future_gauge_are_excluded(self):
        glm = dict(status="received", received=30, latest=(DECISION - M).isoformat(),
                   generated=DECISION.isoformat())
        row = dict(goes=image([3., 3., 3.]), flashes=1)
        def pair(bulletin, delay):
            gauge = dict(mm={"15": 3}, end=(DECISION + delay*M).isoformat())
            blu = dict(status="received", rows={"A": gauge}, retrieved=DECISION.isoformat())
            meta = dict(blu=blu, glm=bulletin, goes=source(), radar=dict(status="disabled"))
            return model.issue(meta, {"A": row}, DECISION)["rows"]["A"]
        first = pair(glm, 1)
        self.assertTrue(first["1"]["alarm"])
        self.assertFalse(first["1"]["without_glm"])
        self.assertFalse(first["2"]["alarm"])
        for invalid in (dict(glm, received=29), dict(glm, latest=(DECISION-16*M).isoformat()),
                        dict(glm, generated=START.isoformat())):
            for delay in (-16, 1):
                self.assertFalse(pair(invalid, delay)["1"]["alarm"])
        valid = pair(dict(status="unavailable"), -5)
        self.assertEqual(valid["1"]["mm"], (12. + 3.)/2)
        self.assertTrue(valid["2"]["alarm"])
        self.assertIsNone(model.forecast({}, 1, [], flashes=4)["alarm"])

    def test_paired_coverage_and_counterfactual_changes(self):
        result = model.new_window()
        positive = model.forecast({"goes": image([7, 8, 0])}, 1, ["goes"])
        negative = model.forecast({"goes": image([0, 1, 7])}, 1, ["goes"])
        for row in (positive, negative):
            for measured in (6., 5.9, None):
                model.add(result, row, measured)
        model.add(result, model.forecast({}, 1, []), 6.)
        self.assertEqual((result["closed"], result["measured"], result["available"]), (7, 5, 6))
        self.assertEqual((result["evaluated"], result["events_without_signal"]), (4, 1))
        comparison = result["comparisons"]["persistence"]
        self.assertEqual(comparison["pairs"], 4)
        for field in ("rescued", "lost", "avoided_false", "added_false"):
            self.assertEqual(comparison[field], 1)

    def test_previous_hour_only_stratifies_an_already_fixed_signal(self):
        signal = model.forecast({"goes": image([8, 0, 9])}, 2, ["goes"])
        result = model.new_window()
        for previous in (.2, .1, None):
            model.add(result, signal, 6., previous=previous, caminho=False)
        self.assertEqual(result["candidate"]["hits"], 3)
        for group in ("wet", "below", "missing"):
            stats = result["by_previous_hour"][group]
            self.assertEqual(stats["candidate"]["hits"], 1)
            self.assertEqual(stats["comparisons"]["caminho"]["rescued"], 1)

    def test_replay_never_uses_files_without_a_publication_catalogue(self):
        with TemporaryDirectory() as directory, patch.object(replay.goes_rain, "_fetch",
                                                             side_effect=AssertionError):
            with self.assertRaises(FileNotFoundError):
                replay.local_frames(Path(directory), DECISION, hashlib.sha256())

    def test_sealed_second_hour_can_be_verified_without_first(self):
        def frames(*args):
            field = np.full((101, 101), 7., dtype=np.float32)
            return [(DECISION - i*M, {POINT: field}) for i in (25, 15, 5)]

        def observation(obs, point, end):
            return 6. if point == POINT and end == START + 120*M else None

        with TemporaryDirectory() as folder, patch.object(nowcast.shadow, "records",
                return_value=(None, None, {})), patch.object(nowcast.shadow, "observation",
                                                           side_effect=observation):
            path = Path(folder)
            self.assertEqual(nowcast.issue(path, path, clock=lambda: DECISION,
                                           fetch=lambda: b"", goes=frames, radar=None), "issued")
            file = nowcast.filename(path, START)
            before = file.read_bytes()
            doc, _ = nowcast.shadow.unseal(file)
            self.assertTrue(doc["short_storm"]["rows"][POINT]["2"]["alarm"])
            early = nowcast.report(path, START + 119*M, path)["short_storm"]
            self.assertEqual(early["scores"]["national"]["2"]["closed"], 0)
            report = nowcast.report(path, START + 120*M, path)
            first, second = report["short_storm"]["scores"]["national"].values()
            self.assertEqual(first["evaluated"], 0)
            self.assertEqual(second["candidate"]["hits"], 1)
            self.assertEqual(second["by_previous_hour"]["missing"]["candidate"]["hits"], 1)
            self.assertIn(model.MODEL, nowcast.markdown(report))
            self.assertEqual(file.read_bytes(), before)
            json.dumps(report, allow_nan=False)
            # Não classificar como prospectiva uma emissão anterior à criação do teste.
            del doc["short_storm"]
            file.unlink()
            nowcast.shadow.seal(file, doc)
            legacy = nowcast.report(path, START + 120*M, path)
            self.assertEqual(legacy["short_storm"]["issues"], 0)
            self.assertEqual(legacy["scores"]["national"]["60"]["combined"]["closed"], 90)
