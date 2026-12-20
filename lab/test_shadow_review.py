"""Casos sintéticos de avaliação. Nenhum valor demonstra desempenho em campo."""
from datetime import datetime, timedelta, timezone
import json
from unittest import TestCase

from . import shadow_review as audit


def sample(day=audit.EXPLORE, **changes):
    row = dict(day=day.isoformat(), point="a", region="Sul", lead="0-6h",
               p=.5, y=1, preds=dict(bayes=.75, equal=.5, base_rate=.5))
    row.update(changes)
    return row


def panel(start, end):
    for offset in range((end-start).days):
        for i, region in enumerate(sorted(audit.REGIONS)):
            for k in range(3):
                y = (offset+i+k) % 2
                preds = dict(bayes=.9 if y else .1, equal=.45, base_rate=.5)
                yield sample(start + timedelta(days=offset), point=f"{i}-{k}", region=region,
                             lead="0-6h" if k else "6-18h", y=y, preds=preds)


class ShadowReviewTests(TestCase):
    def test_no_data_never_means_zero_error(self):
        report = audit.review([], as_of=audit.REVIEW_AT)
        json.dumps(report, allow_nan=False)
        for section in report, report["confirmation"]:
            self.assertEqual(section["status"], "insufficient_support")
            self.assertFalse(section["publish_allowed"])
            candidate = section["candidates"]["bayes"]
            self.assertIsNone(candidate["coverage"])
            self.assertIsNone(candidate["comparisons"]["app"]["brier"])
            self.assertIsNone(candidate["comparisons"]["app"]["ci95"])
            self.assertFalse(candidate["request_scientific_review"])

    def test_rejects_malformed_data_and_inconsistent_protocol(self):
        for row in (sample(p=87), sample(p=True), sample(y=None), sample(y=2),
                    sample(preds={"dry":.1}), sample(preds={"app":.5}),
                    sample(preds={"bayes":float("nan")}), sample(preds={"equal":-.1}),
                    sample(protocol="experimental"), sample(region="Norte"), sample(lead="")):
            with self.subTest(row=row), self.assertRaises(ValueError):
                audit.review([sample(), row])
        with self.assertRaises(ValueError):
            audit.review([], as_of=datetime(2027, 10, 4))
        with self.assertRaises(ValueError):
            audit.review([], protocol="br-rain-v2")

    def test_brier_same_pairs_and_abstention(self):
        rows = [
            sample(p=.29, y=1, preds=dict(bayes=.30, equal=.5)),
            sample(p=.30, y=0, preds=dict(bayes=.30, base_rate=0)),
            sample(p=.2, y=1, preds=dict(bayes=None, equal=1)),
            sample(p=.1, y=0, preds={}),
        ]
        report = audit.review(rows)
        candidate = report["candidates"]["bayes"]
        self.assertEqual(candidate["coverage"], .5)
        self.assertEqual(candidate["abstentions"], 2)
        self.assertEqual(candidate["abstained_events"], 1)
        self.assertIn("abstentions", candidate["blocked_by"])
        app = candidate["comparisons"]["app"]
        self.assertEqual((app["hits"], app["misses"], app["false_alarms"]), (1, 0, 1))
        self.assertEqual((app["hits_ref"], app["misses_ref"], app["false_alarms_ref"]), (0, 1, 1))
        self.assertAlmostEqual(app["brier"], (.7**2+.3**2)/2)
        self.assertAlmostEqual(app["brier_ref"], (.71**2+.3**2)/2)
        self.assertAlmostEqual(candidate["delta_brier_with_app_fallback"], app["delta_brier"]/2)
        self.assertEqual(candidate["comparisons"]["equal"]["n"], 1)
        self.assertAlmostEqual(candidate["comparisons"]["equal"]["delta_brier"], .7**2-.5**2)
        self.assertAlmostEqual(candidate["comparisons"]["base_rate"]["delta_brier"], .3**2)
        self.assertEqual(candidate["comparisons"]["dry"]["misses_ref"], 1)
        self.assertEqual(report["candidates"]["stack"]["coverage"], 0)

    def test_no_peeking_or_mixing_periods(self):
        rows = [sample(day) for day in (audit.EXPLORE-timedelta(days=1), audit.EXPLORE,
                                        audit.START-timedelta(days=1), audit.START,
                                        audit.END-timedelta(days=1), audit.END)]
        for now, status in [(None, "locked"),
                            (audit.REVIEW_AT-timedelta(seconds=1), "locked"),
                            (audit.REVIEW_AT+timedelta(seconds=1), "requires_frozen_cut")]:
            report = audit.review(rows, as_of=now)
            self.assertEqual(report["support"]["n"], 2)
            self.assertEqual(report["confirmation"]["status"], status)
            self.assertNotIn("candidates", report["confirmation"])
            self.assertFalse(report["request_scientific_review"])
        cutoff = audit.REVIEW_AT.astimezone(timezone(timedelta(hours=-3)))
        opened = audit.review(rows, as_of=cutoff)["confirmation"]
        self.assertEqual(opened["support"]["n"], 2)
        self.assertIn("incomplete_window", opened["support"]["blocked_by"])
        earlier = datetime(2026, 12, 21, tzinfo=timezone.utc)
        self.assertEqual(audit.review(rows, as_of=earlier)["support"]["n"], 0)

    def test_full_weeks_not_individual_station_hours(self):
        rows = [sample(audit.EXPLORE+timedelta(weeks=i)) for i in range(8)]
        a = audit.review(rows)
        self.assertIn("concentrated", a["support"]["blocked_by"])
        self.assertIn("missing_region", a["support"]["blocked_by"])
        c = a["candidates"]["bayes"]["comparisons"]["app"]
        self.assertEqual(c["ci95"], [-.1875, -.1875])
        self.assertIsNone(c["ci_adjusted"])
        # Dois locais sempre opostos no mesmo bloco. O IC deveria colapsar.
        both = rows + [dict(r, point="b", preds=dict(bayes=.25)) for r in rows]
        d = audit.review(both)["candidates"]["bayes"]["comparisons"]["app"]
        self.assertEqual(d["ci95"], [.0625, .0625])
        self.assertIsNone(audit.review(rows[:7])["candidates"]["bayes"]["comparisons"]["app"]["ci95"])

    def test_streamed_targets_remain_independent(self):
        one, two = audit.Review(), audit.Review()
        row = sample()
        one.add(row)
        row.update(y=0)
        two.add(row)
        self.assertEqual(one.finish(), audit.review([sample()]))
        self.assertEqual(two.finish(), audit.review([sample(y=0)]))

    def test_exploration_cannot_approve(self):
        result = audit.review(panel(audit.EXPLORE, audit.START))
        self.assertEqual(result["status"], "descriptive_only")
        self.assertFalse(result["request_scientific_review"])
        self.assertFalse(result["publish_allowed"])
        self.assertEqual(result["candidates"]["bayes"]["blocked_by"], [])

    def test_single_review_no_automatic_promotion(self):
        rows = panel(audit.START, audit.END)
        result = audit.review(rows, as_of=audit.REVIEW_AT)
        final = result["confirmation"]
        self.assertEqual(final["status"], "scientific_review")
        self.assertEqual(final["contrasts"], 27)
        self.assertEqual(final["support"]["blocks"], 26)
        self.assertTrue(result["request_scientific_review"])
        self.assertFalse(result["publish_allowed"] or final["publish_allowed"])
        bayes = final["candidates"]["bayes"]
        self.assertTrue(bayes["request_scientific_review"])
        for ref in audit.REFERENCES:
            comp = bayes["comparisons"][ref]
            self.assertLess(comp["ci_adjusted"][1], 0)
            self.assertGreaterEqual(comp["ci_adjusted"][1], comp["ci95"][1])
        self.assertIsNone(bayes["comparisons"]["dry"]["ci_adjusted"])
        self.assertFalse(final["candidates"]["logistic"]["request_scientific_review"])
        json.dumps(result, allow_nan=False)

    def test_smaller_global_brier_cannot_hide_losses_or_missing_data(self):
        rows = list(panel(audit.START, audit.END))
        for row in rows:
            if row["region"] == "Sul" and row["y"] == 1:
                row["preds"]["bayes"] = .29
            if row["region"] == "Norte":
                del row["preds"]["equal"]
        del rows[0]["preds"]["bayes"]
        final = audit.review(rows, as_of=audit.REVIEW_AT)["confirmation"]
        self.assertEqual(final["status"], "inconclusive")
        c = final["candidates"]["bayes"]
        self.assertLess(c["comparisons"]["app"]["delta_brier"], 0)
        self.assertGreater(c["by_region"]["Sul"]["misses"], 0)
        self.assertTrue({"worse_by_region", "worse_by_lead", "abstentions", "coverage_equal"}
                        <= set(c["blocked_by"]))
        self.assertFalse(final["request_scientific_review"])
