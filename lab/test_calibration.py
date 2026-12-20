"""Reconstituição temporal e comparações pareadas sem consultas à rede."""
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import calibration as c, test_extremes as fixture

H = c.HOUR
T = fixture.END


def forecast(**changes):
    sample = c.Forecast(T-3*H, T, fixture.POINT, "Norte", "storm", "v/1",
                        dict(rain=.3, heavy=.1, point=.2))
    return replace(sample, **changes)


def training():
    x = forecast().features("rain")
    return [dict(x, p=(i % 5)/4, y=int(i < 45), kind="storm" if i < 50 else "drizzle")
            for i in range(100)]


class ForecastTests(TestCase):
    def test_weather_code_and_lead_are_forecast_features(self):
        for code, key in ((0, "dry"), (48, "dry"), (53, "drizzle"), (61, "rain"),
                          (82, "showers"), (95, "storm"), (99., "storm"), (85, "other"),
                          (True, "other"), (None, "other"), ("80", "other")):
            self.assertEqual(c.rain_type(code), key)
        for hours, lead in ((0, "0-2h"), (2, "2-6h"), (6, "6-18h"), (18, "18-48h"), (48, "48-72h")):
            x = forecast(decision=T-H-hours*H).features("rain")
            self.assertEqual(x["horizon"], lead)
        for when in (T, T-73*H):
            with self.assertRaises(ValueError):
                forecast(decision=when).features("point")

    def test_degenerate_fold_is_not_turned_into_a_dry_or_zero_forecast(self):
        self.assertIn("events", c.fit([dict(x, y=0) for x in training()])["blocked_by"])
        self.assertIsNone(c.predict(c.fit([]), {}))
        self.assertIn("distinct", c.fit([dict(x, p=.4) for x in training()])["blocked_by"])

    def test_contextual_shift_has_no_access_to_label_and_reverts_to_common_curve(self):
        model = c.fit(training())
        x = forecast().features("rain")
        storm = c.predict(model, x)
        self.assertEqual(c.predict(model, dict(x, y=0)), storm)
        self.assertEqual(c.predict(model, dict(x, y=1, mm=42)), storm)
        self.assertEqual(set(storm), set(c.METHODS))
        self.assertGreater(storm["context"], storm["pooled"])
        drizzle = c.predict(model, dict(x, kind="drizzle"))
        self.assertLess(drizzle["context"], drizzle["pooled"])
        self.assertEqual(storm["local"], drizzle["local"])
        for change in (dict(kind="other"), dict(region="Sul"), dict(horizon="0-2h")):
            unknown = c.predict(model, dict(x, **change))
            self.assertEqual(unknown["context"], unknown["pooled"])
        for p in (0., .29, .30, 1.):
            for kind in ("storm", "drizzle"):
                out = c.predict(model, dict(x, kind=kind, p=p))
                self.assertEqual(out["preserve"] >= .30, p >= .30)
                self.assertTrue(all(0 <= q <= 1 for q in out.values()))

    def test_heavy_cannot_exceed_rain_and_requires_the_two_originals(self):
        model = c.fit(training())
        models = dict(rain=model, heavy=c.fit([dict(x, y=1-x["y"]) for x in training()]), point=model)
        outputs = c.alternatives(models, forecast())
        for key in c.METHODS:
            self.assertLessEqual(outputs["heavy"][key], outputs["rain"][key])
        row = forecast(probabilities=dict(rain=None, heavy=.1, point=.4))
        self.assertIsNone(c.alternatives(models, row)["heavy"])
        self.assertIsNone(c.alternatives(dict(models, rain=c.fit([])), forecast())["heavy"])

    def test_scoring_same_pairs_gaps_daily_regressions_and_changes(self):
        score = c.Evaluation()
        with self.assertRaises(ValueError):
            score.total.add(forecast().features("point"), 1, {"app": .75, "iso": None})
        for i, (p, q, mm) in enumerate(((.3, .2, 0.), (.3, .2, .15), (.2, .3, 0.), (.2, .1, .2))):
            row = forecast(point=f"S{i}", probabilities={"point": p})
            score.add(row, mm, "point", {k: p if k == "app" else q for k in c.METHODS},
                      {("Norte", "2-6h"): .4})
        score.add(forecast(), None, "point", None, {})
        score.add(forecast(probabilities={"point": None}), 9, "point", None, {})
        score.add(forecast(), .15, "point", None, {})
        report = score.result()
        self.assertEqual(report["seen_in_training"], dict(local=4, context=0))
        self.assertEqual(report["coverage"], .8)
        self.assertEqual(report["gaps"], dict(observation=1, original=1, no_fit=1, events_without_fit=1))
        total = report["total"]
        self.assertEqual((total["n"], total["events"], total["days"], total["stations"]), (4, 2, 1, 4))
        s = total["scores"]["bayes"]
        self.assertAlmostEqual(s["brier"], (.2**2+.8**2+.3**2+.9**2)/4)
        self.assertEqual(s["delta_misses"], 1)
        self.assertEqual(s["changes"], dict(false_added=1, false_removed=1, lost=1))
        self.assertEqual(s["regressions"], ["delta_brier", "delta_misses"])
        for dim in ("region", "lead", "type", "cell", "version", "day"):
            group, = report["groups"][dim].values()
            self.assertEqual(group["scores"]["bayes"]["regressions"], s["regressions"])
            self.assertEqual(group["n"], 4)


class ArchiveTests(TestCase):
    def setUp(self):
        self.fixture = fixture.ExtremeTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.data = self.fixture.data

    def snapshot(self, p, code=81, **kwargs):
        build = self.fixture.sample

        def sample(decision, model, values):
            if model == "best_match":
                values = dict(values, provider_probability=p, weather_code=code)
            return build(decision, model, values)

        with patch.object(self.fixture, "sample", sample):
            self.fixture.snapshot(.1, **kwargs)

    def test_latest_eligible_snapshot_and_missing_provider_are_not_backfilled(self):
        self.snapshot(.6, ahead=7)
        self.snapshot(None, 55, ahead=3)
        self.snapshot(.7, ahead=2, delay=H)
        self.fixture.observe(.15)
        files, panels, _, counts = c.sh.records(self.data, T-8*H, T+H)
        row, = c.snapshots(self.data, files, panels, T-8*H, T+H, counts)
        self.assertEqual(row.kind, "drizzle")
        self.assertIsNone(row.probabilities["point"])
        result = c.evaluate(self.data, lambda: T+H)
        self.assertEqual(result["selected"], 1)
        self.assertEqual(result["tasks"]["point"]["gaps"]["original"], 1)
        self.assertEqual(result["tasks"]["rain"]["total"]["n"], 0)
        self.assertIn("Ainda sem pares", c.markdown(result))

    def test_no_revisions_backdated_or_late_observations_in_training(self):
        self.snapshot(.6)
        self.fixture.observe(8)
        batch = next(fixture.collect.read(self.data/"inmet-00.jsonl.gz"))
        batch["values"]["precipitation_mm"] = 0
        fixture.collect.save(self.data/"inmet-01.json", "inmet", [batch], [], [], T+3*H/4,
                             panel=c.s.STATIONS)
        files, panels, _, counts = c.sh.records(self.data, T-8*H, T+H)
        rows = list(c.snapshots(self.data, files, panels, T-8*H, T+H, counts))
        for cutoff, n in ((T+H/3, 0), (T+H/2, 1), (T+H, 0)):
            obs = c.observations(files, panels, T-8*H, cutoff)
            _, support = c.train(rows, obs, T-8*H, cutoff)
            for task in c.sh.TASKS:
                self.assertEqual(support[task]["events"], n)
        self.assertEqual(support["rain"]["n"], 1)
        # Mesmo um índice com resposta posterior não habilita uma hora aberta.
        _, support = c.train(rows, obs, T-8*H, T)
        self.assertEqual(support["heavy"]["n"], 0)
        self.assertEqual(c.evaluate(self.data, lambda: T)["selected"], 0)

    def test_end_to_end_without_forecast_or_observation_leakage(self):
        self.snapshot(.6)
        self.fixture.observe(.15)
        with patch.object(fixture, "END", T+6*H):
            self.snapshot(.7, ahead=4)
            self.snapshot(.8, ahead=2)
        result = c.evaluate(self.data, lambda: T+7*H)
        first, second = result["folds"]
        self.assertEqual(second["cutoff"], c.s.iso(T+2*H))
        self.assertEqual(first["tasks"]["point"]["n"], 0)
        self.assertEqual(second["tasks"]["point"]["events"], 1)
        self.assertEqual(second["tasks"]["rain"]["events"], 0)
        self.assertEqual(second["tasks"]["rain"]["n"], 1)
        self.assertEqual(result["tasks"]["rain"]["gaps"]["observation"], 1)

    def test_reserved_period_is_never_scored_or_fitted(self):
        with TemporaryDirectory() as folder:
            result = c.evaluate(Path(folder), lambda: c.sh.FINAL+H)
        self.assertFalse(result["publish_allowed"])
        self.assertEqual(result["as_of"], c.s.iso(c.sh.LOCK))
        self.assertFalse(result["folds"])
        with self.assertRaises(ValueError):
            forecast(decision=c.sh.LOCK-H, end=c.sh.LOCK+H).features("rain")
        json.dumps(result, allow_nan=False)
