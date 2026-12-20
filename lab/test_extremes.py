"""Casos sintéticos de chuva intensa, sobreposições e informação ausente."""
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import collect, extremes as ex, operational as op, sources as s

H = collect.HOUR
END = ex.LAUNCH + 12*H
POINT = "IN81609"


class ExtremeTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)/"data"
        self.archive = Path(folder.name)/"benchmarks"

    def sample(self, decision, model, values):
        return dict(point_id=POINT, source="open-meteo", model=model, kind="forecast",
                    interval_start=s.iso(END-H), valid_at=s.iso(END), duration_minutes=60,
                    retrieved_at=s.iso(decision), quality="ok", values=values)

    def observe(self, mm, *, station="81609", quality="ok"):
        decision = END+H/3
        row = self.sample(decision, "automatic", dict(precipitation_mm=mm))
        row.update(source="INMET", station_id=station, kind="observation",
                   distance_km=0, elevation_delta_m=0, quality=quality)
        collect.save(self.data/"inmet-00.json", "inmet", [row], [], [], decision, panel=s.STATIONS)

    def snapshot(self, p6, *, ahead=3, delay=H/6, partial=False, corrupt_ref=False):
        decision = END - ahead*H
        models = {k: .5 for k in op.MODELS}
        rows = [self.sample(decision, k, dict(precipitation_mm=v)) for k,v in models.items()]
        for k in op.ENSEMBLES:
            members = [0.] * op.MEMBERS[k[9:]][1]
            members[0] = 2.8
            if partial and k == op.ENSEMBLES[0]:
                members[-1] = None
            models[k] = members
            rows.append(self.sample(decision, k, dict(members_mm=members)))
        info = collect.save(self.data/f"forecasts-{ahead}.json", "forecasts", rows, [], [],
                            decision, panel=s.STATIONS)
        raw = info["sha256"]
        row = dict(point=POINT, region="Norte", end=s.iso(END),
                   app=dict(pop=.55, p6=p6, median=.5, wet_median=.6),
                   rain=op.references(models, .2), heavy=op.references(models, 6))
        if corrupt_ref:
            row["heavy"]["equal"] = .72
        payload = gzip.compress(collect.encode(row))
        target = self.archive/decision.strftime("%Y/%m/%d")/(raw+".json")
        collect.atomic(target.with_suffix(".jsonl.gz"), payload)
        collect.atomic(target, collect.encode(dict(schema=1, input=raw, panel="stations.csv",
                       decision_at=s.iso(decision), generated_at=s.iso(decision+delay),
                       records=1, release="test", engine="test", sha256=s.digest(payload))))
        return target

    def report(self, at=END+H):
        return ex.evaluate(self.data, self.archive, clock=lambda:at)

    def test_calendar_includes_hours_without_records_and_excludes_unfinished(self):
        n = len(s.stations()) + len(s.read_panel(s.CEMADEN))
        self.assertEqual(self.report(ex.LAUNCH+H)["calendar"]["opportunities"], 0)
        self.assertEqual(self.report(ex.LAUNCH+H+H/3600)["calendar"]["opportunities"], n)
        self.assertEqual(self.report(ex.LAUNCH+H*3)["calendar"]["opportunities"], 2*n)

    def test_zero_is_scored_when_one_member_is_missing(self):
        self.snapshot(0, partial=True)
        self.observe(7.2)
        report = self.report()
        self.assertFalse(report["publish_allowed"])
        case, = report["heavy_cases"]
        self.assertEqual(case["raw"]["members"], 121)
        self.assertEqual(case["raw"]["members_ge6"], 0)
        self.assertEqual(case["raw"]["maximum_mm"], 2.8)
        self.assertIsNone(case["equal_p6"])
        r = report["total"]["heavy"]
        self.assertEqual((r["zeros"]["events"], r["zeros"]["n"]), (1, 1))
        self.assertEqual((r["all_app"]["misses"], r["paired_app"]["n"]), (1, 0))
        self.assertEqual(report["total"]["rain"]["all_app"]["hits"], 1)
        for rows in report["breakdown"].values():
            self.assertEqual(sum(item["heavy"]["all_app"]["n"] for item in rows), 1)
        self.assertIn("0/121", ex.markdown(report))

    def test_latest_available_selected_without_outcome_or_double_count(self):
        self.snapshot(.4, ahead=7)
        self.snapshot(0, ahead=3, delay=H/2)
        self.snapshot(.7, ahead=2, delay=H/2+H/3600)  # tarde demais
        self.observe(6)
        report = self.report()
        r = report["total"]["heavy"]
        self.assertEqual((r["eligible"], r["all_app"]["misses"]), (1, 1))
        self.assertEqual(report["counts"]["earlier_releases"], 1)
        self.assertEqual(report["counts"]["late_or_replayed_batches"], 1)
        self.assertEqual(r["paired_app"]["n"], 1)
        self.assertEqual(r["paired_equal"]["n"], 1)
        self.assertEqual(r["paired_equal"]["brier"], 1)

    def test_absent_probability_is_not_zero_or_replaced_by_previous_lot(self):
        self.snapshot(0, ahead=7)
        self.snapshot(None)
        self.observe(9)
        r = self.report()["total"]["heavy"]
        self.assertEqual((r["eligible"], r["measured"], r["events_without_probability"]), (1, 1, 1))
        self.assertEqual((r["zeros"]["n"], r["all_app"]["n"], r["all_app"]["misses"]), (0, 0, 0))

    def test_observations_outside_protocol_and_cutoff(self):
        self.snapshot(0, ahead=1, delay=0*H)  # geração no início da hora
        self.observe(6)
        self.assertEqual(self.report(END+H/3)["without_eligible_snapshot"]["heavy"], 0)
        report = self.report()
        self.assertEqual(report["without_eligible_snapshot"]["heavy"], 1)
        self.assertEqual(report["total"]["heavy"]["eligible"], 0)
        self.assertFalse(report["heavy_cases"])
        self.assertIn("Pares com medição em 0", ex.markdown(report))

    def test_no_inference_from_missing_invalid_or_mismatched_gauge(self):
        self.snapshot(.5)
        self.assertEqual(self.report()["total"]["heavy"]["measured"], 0)
        for station, mm, quality in (("81609", 501, "ok"), ("99999", 7, "ok"),
                                     ("81609", 7, "suspect"), ("81609", None, "ok")):
            with self.subTest(station=station, mm=mm, quality=quality):
                self.observe(mm, station=station, quality=quality)
                r = self.report()["total"]["heavy"]
                self.assertEqual((r["all_app"]["false_alarms"], r["all_app"]["n"]), (0, 0))
                for path in self.data.glob("inmet-*"):
                    path.unlink()

    def test_reference_cannot_differ_from_original_and_archive_must_be_intact(self):
        target = self.snapshot(.2, corrupt_ref=True)
        with self.assertRaisesRegex(ValueError, "referências"):
            self.report()
        target.with_suffix(".jsonl.gz").write_bytes(b"damaged")
        with self.assertRaisesRegex(ValueError, "inconsistente"):
            self.report()
        target.unlink()
        self.assertEqual(self.report()["counts"]["no_snapshot"], 1)

    def test_thresholds_and_sensitivity_on_identical_pairs(self):
        group = ex.Evaluation()
        for p, y in ((0, 1), (0, 0), (.004, 1), (.15, 0), (.30, 1), (.30, 0), (.8, None), (None, 1)):
            group.add(p, .5, y)
        r = group.result()
        self.assertEqual(r["zeros"], dict(n=2, events=1, rounded_n=1, rounded_events=1,
                                          observed_frequency=.5))
        self.assertEqual((r["all_app"]["hits"], r["all_app"]["false_alarms"]), (1, 1))
        self.assertEqual(r["any_signal"], dict(hits=2, misses=1, false_alarms=2, correct_negatives=1))
        self.assertEqual((r["all_app"]["n"], r["paired_equal"]["n"]), (6, 6))
