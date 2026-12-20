"""Comparador do aplicativo com arquivos sintéticos, sem rede ou chave."""
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect, operational as op, sources as s

H = collect.HOUR
END = datetime(2026,12,19,7,tzinfo=s.UTC)
DECISION = END-3*H


class OperationalTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)/"data"
        self.archive = Path(folder.name)/"benchmarks"

    def row(self, model, **values):
        return dict(source="open-meteo", model=model, point_id="IN81609",
                    valid_at=s.iso(END), interval_start=s.iso(END-H), duration_minutes=60,
                    kind="forecast", quality="ok", retrieved_at=s.iso(DECISION), values=values)

    def save(self, name, rows, decision, suffix="04"):
        collect.save(self.data/f"{name}-{suffix}.json", name, rows, [], [], decision, panel=s.STATIONS)

    def generate(self, complete=True, observed=2, repeat=False):
        rows = [self.row(k,precipitation_mm=1) for k in op.MODELS]
        for k in op.ENSEMBLES:
            members = [0]*op.MEMBERS[k[9:]][1]
            if not complete:
                members[-1] = None
            rows.append(self.row(k,members_mm=members))
        self.save("forecasts",rows,DECISION)
        if repeat:
            self.save("forecasts",rows,DECISION+H/2,"05")
        obs = dict(self.row("automatic",precipitation_mm=observed),
                   source="INMET",station_id="81609", distance_km=0, elevation_delta_m=0,
                   kind="observation",retrieved_at=s.iso(END+H))
        self.save("inmet",[obs],END+H)
        wn = dict(self.row(s.WN3,p10_mm=0,p50_mm=1.5,p90_mm=2),
                  kind="hindcast",retrieved_at=s.iso(END+2*H))
        self.save("hindcasts",[wn],END+2*H)

    def score(self, at=END+3*H):
        return op.evaluate(self.data,self.archive,clock=lambda:at)

    def test_freeze_and_pair(self):
        self.generate()
        early = self.score(DECISION+H/12)
        self.assertEqual(early["counts"]["pending"],1)
        self.assertEqual(early["groups"],[])
        with patch.object(op,"run_js",side_effect=AssertionError):
            result = self.score()
        self.assertFalse(result["publish_allowed"])
        group, = result["groups"]
        self.assertEqual((group["phase"],group["lead"]),("prospective","1-6h"))
        self.assertEqual(group["paired_rain"],1)
        self.assertEqual(group["paired"]["rain"]["equal"]["brier"],1)
        self.assertEqual(group["paired"]["rain"]["best_match"]["brier"],0)
        self.assertNotIn(s.WN3,group["paired"]["rain"])
        history = group["retrospective_only"]
        self.assertEqual(history["volume_mm"]["wn3_p50"]["mae"],.5)
        self.assertEqual(history["volume_mm"]["app_median"]["mae"],1)
        self.assertEqual(history["wn3_pinball"][50]["loss_mm"],.25)
        self.assertIn("Calculado antes",op.markdown(result))
        self.assertEqual(sum(v.get("pending",0) for v in early["versions"]), 1)
        self.assertEqual(sum(v.get("prospective",0) for v in result["versions"]), 1)
        self.assertIn("Cobertura por versão", op.markdown(result))
        self.assertIn("★", op.markdown(result))
        next(self.archive.rglob("*.gz")).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.score()

    def test_replay_partial_and_overlap(self):
        self.generate(complete=False,repeat=True)
        result = self.score()
        self.assertEqual(result["counts"]["overlap"],1)
        group, = result["groups"]
        self.assertEqual(group["phase"],"replay")
        self.assertEqual(group["paired_rain"],0)
        self.assertEqual(group["app_all"]["rain"]["n"],1)

    def test_missing_not_dry(self):
        self.generate(observed=None)
        group, = self.score()["groups"]
        self.assertEqual((group["measured"],group["paired_rain"]),(0,0))

    def test_real_js_median_and_isolation(self):
        first,second = op.run_js([[dict(end=7200000,models={"ecmwf_ifs":1,"icon_seamless":0})],
                                  [dict(end=7200000,models={})]],DECISION)
        p = first[0]
        self.assertEqual((p["pop"],p["median"],p["wet_median"]),(.5,.5,1))
        self.assertIsNone(second[0]["pop"])

    def test_keep_hours_without_new_forecasts(self):
        rows = [dict(self.row("ecmwf_ifs",precipitation_mm=i),valid_at=s.iso(END+i*H))
                for i in (0,1,2)]
        row, = collect.keep_hours(rows,{s.iso(END+H)})
        self.assertEqual((row["previous_mm"],row["next_mm"]),(0,2))

    def test_neighbors_and_missing_center(self):
        models = {"ecmwf_ifs":0, "icon_seamless":0, "ecmwf_ifs_next_mm":2,
                  "icon_seamless_previous_mm":2, "gfs_seamless_previous_mm":6}
        prediction, = op.run_js([[dict(end=7200000,models=models)]],DECISION)
        self.assertAlmostEqual(prediction[0]["pop"],.15/(.4+.15))
        self.assertEqual(prediction[0]["p6"],0)

    def test_quantile_order_and_history_only(self):
        self.generate()
        bad = dict(self.row(s.WN3,p10_mm=3,p50_mm=.5,p90_mm=1),
                   kind="hindcast",retrieved_at=s.iso(END+H))
        recent = dict(bad,values={"p50_mm":99},retrieved_at=s.iso(END+H/2))
        self.save("hindcasts",[bad,recent],END+H,"early")
        group, = self.score()["groups"]
        history = group["retrospective_only"]
        self.assertEqual(history["volume_mm"]["wn3_p50"]["mae"],.5)
