"""A idade do dado é calculada uma vez por emissão, sem rede ou relógio real."""
from datetime import timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import nowcast, nowcast_latency as latency
from .collect import encode
from .science.archive import utc


DECISION = utc("2026-12-20T19:48:00Z")


def issue():
    def stamp(seconds):
        return (DECISION + timedelta(seconds=seconds)).isoformat()

    return dict(
        decision=stamp(0), sealed=stamp(5), immediate=stamp(90), start=stamp(720),
        sources=dict(
            goes=dict(status="received", ends=[stamp(i) for i in (-1687.5, -1087.5, -487.5)]),
            glm=dict(status="received", latest=stamp(-660), generated=stamp(-600)),
            radar=dict(status="received", ends=[stamp(i) for i in (-700, -400, -100)])),
        rows={"A": dict(immediate={"15": 0., "120": None}),
              "B": dict(immediate={"15": 1., "120": 2.})})


class LatencyTests(unittest.TestCase):
    def test_uses_observation_end_including_fraction_and_distinct_starts(self):
        audit = latency.Audit((15, 120))
        audit.add(issue())
        timing = audit.summary(1)
        self.assertEqual(timing["lead_to_immediate_s"]["median"], 85)
        sources = timing["sources"]
        image = sources["goes"]
        self.assertEqual(image["age_at_close_s"]["median"], 492.5)
        self.assertEqual(image["age_at_immediate_s"]["median"], 577.5)
        self.assertEqual(image["age_at_start_s"]["median"], 1207.5)
        self.assertEqual(image["age_at_immediate_end_s"]["15"]["median"], 1477.5)
        self.assertEqual(image["age_at_immediate_end_s"]["120"]["max"], 7777.5)
        self.assertEqual(sources["glm"]["age_at_close_s"]["median"], 665)
        self.assertEqual(sources["radar"]["age_at_close_s"]["median"], 105)

    def test_missing_images_and_expired_glm_are_excluded_even_with_timestamps(self):
        audit = latency.Audit((15, 120))
        for status in ("stale", "partial", "disabled"):
            doc = issue()
            for source in doc["sources"].values():
                source["status"] = status
            audit.add(doc)
        missing = issue()
        missing["sources"]["goes"]["ends"].pop()
        missing["sources"]["glm"]["latest"] = missing["sealed"]
        missing["sources"]["radar"].pop("ends")
        audit.add(missing)
        for source in audit.summary(4)["sources"].values():
            self.assertIsNone(source["age_at_close_s"])
            self.assertIsNone(source["age_at_immediate_end_s"]["15"])
            self.assertEqual((source["available"], source["missing"]), (0, 4))
        audit.add(issue())
        for source in audit.summary(5)["sources"].values():
            self.assertEqual((source["available"], source["missing"]), (1, 4))

    def test_coverage_counts_dry_predictions_empty_issues_and_unissued_slots(self):
        audit = latency.Audit((15, 120))
        audit.add(issue())
        second = issue()
        second["sources"]["goes"]["ends"][-1] = DECISION.isoformat()
        second["rows"]["A"]["immediate"] = {"15": None, "120": False}
        second["rows"]["B"]["immediate"] = {"15": None, "120": -1.}
        audit.add(second)
        timing = json.loads(encode(audit.summary(5)))
        self.assertEqual(timing["missing_slots"], 3)
        self.assertEqual(timing["sources"]["goes"]["age_at_close_s"],
                         dict(min=5., median=248.75, max=492.5))
        self.assertEqual(timing["immediate"]["15"],
                         dict(available=2, expected=10, missing_in_issues=2,
                              not_issued=6, empty_issues=1))
        self.assertEqual(timing["immediate"]["120"]["available"], 1)
        table = "\n".join(latency.markdown(timing))
        self.assertIn("| 15 min | 2 / 10 | 2 | 6 | 1 |", table)
        self.assertLess(table.index("| 15 min |"), table.index("| 120 min |"))

    def test_no_samples_no_fictitious_age_and_invalid_coverage(self):
        audit = latency.Audit((15, 120))
        blank = audit.summary(0)
        self.assertIsNone(blank["lead_to_immediate_s"])
        self.assertIn("| Radar | 0 / 0 | — |", "\n".join(latency.markdown(blank)))
        audit.add(issue())
        with self.assertRaises(ValueError):
            audit.summary(0)
        other = issue()
        del other["rows"]["B"]
        with self.assertRaises(ValueError):
            audit.add(other)

    def test_report_uses_original_slot_count_without_editing_the_issue(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(nowcast.issue(folder, folder, clock=lambda: DECISION,
                                           fetch=lambda: b"", goes=None, radar=None), "issued")
            path = nowcast.filename(folder, nowcast.next_slot(DECISION))
            original = path.read_bytes()
            report = nowcast.report(folder, DECISION+timedelta(minutes=42))
            self.assertEqual(path.read_bytes(), original)
        self.assertEqual(report["slots"], 3)
        timing = json.loads(encode(report))["latency"]
        self.assertEqual((timing["slots"], timing["missing_slots"]), (3, 2))
        self.assertEqual(timing["immediate"]["15"]["not_issued"], 2*len(nowcast.SITES))
        self.assertEqual(timing["immediate"]["120"]["missing_in_issues"], len(nowcast.SITES))
        self.assertIn("Idade dos dados e cobertura imediata", nowcast.markdown(report))
