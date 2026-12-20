"""Casos sintéticos para o comparativo aberto de fontes de chuva."""
import json
import sys
from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from . import paired_sources as ps, test_extremes as fixtures


class MetricsTests(TestCase):
    def test_different_rain_definitions_and_inclusive_alerts(self):
        rows = [ps.Pair(mm, {"path": .30, "point": p}, {}, {})
                for mm, p in ((.1, .30), (.15, .60), (.2, .25), (0, None))]
        result = ps.audit(rows)
        self.assertEqual(result["target_disagreements"], 1)
        self.assertEqual(result["overlap"], dict(path_false=3, point_available=2,
                         point_alert_30=2, point_probable_60=1, point_native_wet=1,
                         point_native_false_30=1))
        native = result["native"]
        self.assertEqual(native["point"]["cuts"]["25"]["hits"], 2)
        self.assertEqual(native["point"]["cuts"]["60"]["hits"], 1)
        self.assertEqual(native["path"]["cuts"]["30"]["false_alarms"], 3)
        direct = result["rain"]["paired"]["point"]
        for key in ("point", "path"):
            self.assertEqual(direct[key]["n"], 3)
            self.assertEqual(direct[key]["events"], 1)
            self.assertEqual(direct[key]["cuts"]["30"]["false_alarms"], 2)
        self.assertEqual(direct["point"]["cuts"]["30"]["misses"], 1)

    def test_bins_zeroes_and_baselines(self):
        score = ps.chances([(0, 1), (.099, 0), (.10, 0), (.30, 0), (1, 0)])
        self.assertEqual(score["zero"], dict(n=1, events=1))
        self.assertEqual([b["lower"] for b in score["bins"]], [0, .1, .3, .9])
        self.assertEqual(score["bins"][0]["n"], 2)
        self.assertEqual(score["bins"][0]["frequency"], .5)
        self.assertAlmostEqual(score["brier"], (1+.099**2+.1**2+.3**2+1)/5)
        self.assertAlmostEqual(score["calibration_gap"], (1-.099+.1+.3+1)/5)
        self.assertEqual(score["baseline_brier"]["always_dry"], .2)
        self.assertEqual(score["baseline_brier"]["always_wet"], .8)
        self.assertAlmostEqual(score["baseline_brier"]["sample_rate"], .16)

    def test_discrimination_perfect_inverted_tied_and_undefined(self):
        for pairs, auc, ap in (([(0, 0), (1, 1)], 1, 1),
                               ([(0, 1), (1, 0)], 0, .5),
                               ([(.4, 1), (.4, 0), (.4, 0)], .5, 1/3),
                               ([(.9, 1), (.6, 0), (.6, 1)], .75, (1+2/3)/2)):
            for sample in (pairs, reversed(pairs)):
                scores = ps.chances(sample)
                self.assertAlmostEqual(scores["roc_auc"], auc)
                self.assertAlmostEqual(scores["average_precision"], ap)
        for pairs in ([], [(0, 0)], [(1, 1)]):
            scores = ps.chances(pairs)
            self.assertIsNone(scores["roc_auc"])
            self.assertIsNone(scores["average_precision"])

    def test_volume_signals_not_probabilities(self):
        rows = [ps.Pair(mm, {}, {}, {"median": 0, "best_match": v}, code)
                for mm, v, code in ((6, 0, 82), (0, 6, 0), (0, .1, 65), (6, None, 67), (0, 0, None))]
        result = ps.audit(rows)
        signal = result["native"]["point_intensity"]
        self.assertEqual((signal["n"], signal["hits"], signal["false_alarms"]), (3, 1, 2))
        score = result["volume"]["paired"]["best_match"]["best_match"]
        self.assertEqual(score["n"], 4)
        self.assertAlmostEqual(score["mae"], 12.1/4)
        self.assertAlmostEqual(score["bias"], .1/4)
        self.assertAlmostEqual(score["always_dry_mae"], 6/4)
        self.assertEqual(result["heavy"]["intensity_pair"]["path"]["n"], 0)
        self.assertEqual(result["heavy"]["intensity_pair"]["point"]["n"], 0)
        self.assertEqual(score["heavy"]["misses"], 1)
        self.assertNotIn("brier", score)
        self.assertNotIn("point", result["heavy"]["common"])


class ArchiveTests(TestCase):
    def setUp(self):
        self.fixture = fixtures.ExtremeTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def snapshot(self, chance, **kwargs):
        build = self.fixture.sample

        def sample(decision, model, values):
            if model == "best_match":
                values = dict(values, provider_probability=chance, weather_code=65)
            return build(decision, model, values)

        with patch.object(self.fixture, "sample", sample):
            self.fixture.snapshot(0, **kwargs)

    def report(self, at=fixtures.END+fixtures.H):
        return ps.evaluate(self.fixture.data, self.fixture.archive, clock=lambda: at)

    def test_partial_ensemble_excludes_only_affected_comparisons(self):
        self.snapshot(.75, partial=True)
        self.fixture.observe(6)
        result = self.report()
        self.assertEqual((result["selected"], result["measured"]), (1, 1))
        self.assertEqual(result["native"]["point_intensity"]["hits"], 1)
        self.assertEqual(result["heavy"]["intensity_pair"]["path"]["misses"], 1)
        self.assertEqual(result["heavy"]["intensity_pair"]["point"]["hits"], 1)
        self.assertEqual(result["heavy"]["path_all"]["zero"], dict(n=1, events=1))
        bad, good, _ = ps.ENSEMBLES
        for key in ("rain", "heavy"):
            group = result[key]
            self.assertEqual(group["common_n"], 0)
            for source, n in ((bad, 0), (good, 1), ("equal", 0)):
                self.assertEqual(group["paired"][source]["path"]["n"], n)
                self.assertEqual(group["paired"][source][source]["n"], n)
        self.assertEqual(result["rain"]["paired"]["point"]["path"]["n"], 1)
        self.assertEqual(result["volume"]["common_n"], 1)
        self.assertEqual(result["volume"]["common"]["ukmo_seamless"]["mae"], 5.5)

    def test_missing_point_is_never_borrowed_from_another_batch(self):
        self.snapshot(.75, ahead=7)
        self.snapshot(None, ahead=3)
        self.snapshot(.8, ahead=2, delay=fixtures.H/2+fixtures.H/3600)
        self.fixture.observe(0)
        result = self.report()
        self.assertEqual((result["selected"], result["measured"]), (1, 1))
        self.assertEqual(result["overlap"]["path_false"], 1)
        self.assertEqual(result["overlap"]["point_available"], 0)
        self.assertEqual(result["rain"]["common_n"], 0)
        self.assertEqual(result["heavy"]["common_n"], 1)
        self.assertEqual(result["volume"]["common_n"], 1)

    def test_missing_measurement_and_bad_archive(self):
        self.snapshot(.6)
        self.fixture.observe(0, station="99999")
        self.assertEqual(self.report()["measured"], 0)
        next(self.fixture.archive.rglob("*.jsonl.gz")).write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "inconsistente"):
            self.report()

    def test_cli_cutoff_and_output(self):
        self.snapshot(.3)
        self.fixture.observe(0)
        output = self.fixture.data.parent/"reports"
        for at, n in ((fixtures.END+fixtures.H/3, 0), (fixtures.END+fixtures.H, 1)):
            args = ["paired_sources", "--data", str(self.fixture.data), "--output", str(output),
                    "--as-of", ps.s.iso(at)]
            with patch.object(sys, "argv", args), redirect_stdout(StringIO()):
                ps.main()
            report = json.loads((output/"paired.json").read_text())
            self.assertFalse(report["publish_allowed"])
            self.assertEqual(report["measured"], n)
            self.assertEqual(report["overlap"]["point_native_false_30"], n)
            self.assertEqual(report["as_of"], ps.s.iso(at))
            md = (output/"paired.md").read_text()
            self.assertEqual(md, ps.markdown(report))
            self.assertIn("Google Weather", md)
            self.assertIn("WeatherNext 3", md)
            self.assertNotIn("None", md)
