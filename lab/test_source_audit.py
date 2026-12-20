"""Validação sem rede da cronologia, geografia e frequência dos avisos experimentais."""
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import collect, operational as op, source_audit as audit, sources as s

H = collect.HOUR
END = audit.extremes.LAUNCH + 3*H
SITE = next(x for x in s.stations() if x["point_id"] == "IN81609")


class SourceTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)/"data"
        self.archive = Path(folder.name)/"benchmarks"

    def snapshot(self, ahead=3, p=.65, distance=.025, delay=H/6):
        d = END - ahead*H
        rows, values = [], {}
        for model, delta in (("gfs_seamless", distance), ("ensemble_gfs_seamless", .14)):
            row = dict(source="open-meteo", model=model, kind="forecast", quality="ok",
                       retrieved_at=s.iso(d), interval_start=s.iso(END-H), valid_at=s.iso(END),
                       duration_minutes=60, point_id=SITE["point_id"], latitude=SITE["latitude"],
                       longitude=SITE["longitude"], grid_lon=SITE["longitude"],
                       grid_lat=SITE["latitude"]+delta if delta is not None else None)
            if model in op.ENSEMBLES:
                values[model] = [0.]*op.MEMBERS[model[9:]][1]
                row["values"] = dict(members_mm=values[model])
            else:
                values[model] = .1
                row["values"] = dict(precipitation_mm=values[model])
            rows.append(row)
        m = collect.save(self.data/f"forecasts-{ahead}.json", "forecasts", rows, [], [], d, panel=s.STATIONS)
        payload = gzip.compress(collect.encode(dict(point=SITE["point_id"], end=s.iso(END),
                                region=SITE["region"], app=dict(pop=p),
                                rain=op.references(values,.2), heavy=op.references(values,6))))
        target = self.archive/d.strftime("%Y/%m/%d")/(m["sha256"]+".json")
        collect.atomic(target.with_suffix(".jsonl.gz"),payload)
        collect.atomic(target,collect.encode(dict(schema=1, input=m["sha256"], panel="stations.csv",
                       decision_at=s.iso(d), generated_at=s.iso(d+delay), release="test", engine="test",
                       sha256=s.digest(payload), records=1)))

    def observe(self, samples):
        d = END+2*H
        rows = [dict(point_id=SITE["point_id"], source="INMET", model="automatic", kind="observation",
                     station_id=SITE["wmo_id"], distance_km=0., elevation_delta_m=0.,
                     valid_at=s.iso(END+k*H), interval_start=s.iso(END+(k-1)*H), duration_minutes=60,
                     retrieved_at=s.iso(d), quality="ok", values=dict(precipitation_mm=mm))
                for k, mm in samples.items()]
        collect.save(self.data/"inmet-00.json","inmet",rows,[],[],d,panel=s.STATIONS)

    def report(self, at=END+3*H):
        return audit.evaluate(self.data, self.archive, clock=lambda:at)

    def test_same_prediction_three_measurements_and_distinct_grids(self):
        self.snapshot()
        self.observe({-1:2, 0:0, 1:.2})
        r = self.report()
        self.assertFalse(r["publish_allowed"])
        self.assertEqual(r["total"]["observations"], 3)
        self.assertEqual(r["total"]["n"], 1)
        self.assertEqual(r["total"]["false_alarms"], 1)
        self.assertEqual(r["total"]["hits"], 0)
        self.assertEqual(r["timing"]["n"], 1)
        self.assertEqual(r["timing"]["false_context"]["both"], 1)
        self.assertAlmostEqual(r["timing"]["brier"]["exact"], .65**2)
        self.assertAlmostEqual(r["timing"]["brier"]["previous"], .35**2)
        self.assertAlmostEqual(r["timing"]["brier"]["next"], .35**2)
        self.assertIsNone(r["total"]["expected_over_observed"])
        for dim, key in (("detailed","0-5"), ("ensemble","15+")):
            rows = {x["key"]:x for x in r["breakdown"][dim]}
            self.assertEqual(rows[key]["n"], 1)
        for dim, rows in r["breakdown"].items():
            self.assertEqual(sum(x["n"] for x in rows), 1, dim)
        self.assertIn("Nenhum horário foi corrigido", audit.markdown(r))

    def test_no_neighbor_used_if_forecast_created_during_previous_interval(self):
        self.snapshot(ahead=2, delay=0*H)
        self.observe({-1:0, 0:.2, 1:1})
        r = self.report()
        self.assertEqual(r["total"]["hits"], 1)
        self.assertEqual(r["timing"]["excluded"]["not_early_enough"], 1)
        self.assertEqual(r["timing"]["n"], 0)

    def test_missing_neighbor_never_becomes_dry(self):
        self.snapshot()
        self.observe({-1:0, 0:0, 1:None})
        r = self.report()
        self.assertEqual(r["total"]["false_alarms"], 1)
        self.assertEqual(r["timing"]["n"], 0)
        self.assertEqual(r["timing"]["false_context"]["neither"], 0)
        self.assertEqual(r["timing"]["excluded"]["neighbor_gap_or_boundary"], 1)

    def test_latest_forecast_controls_distance_and_missing_grid_does_not_hide_pair(self):
        self.snapshot(ahead=4,p=.5,distance=.1)
        self.snapshot(ahead=3,p=0,distance=None)
        self.observe({0:1})
        r = self.report()
        self.assertEqual((r["total"]["forecasts"], r["total"]["misses"]), (1,1))
        self.assertEqual(r["counts"]["earlier_releases"], 1)
        self.assertEqual(r["total"]["expected_over_observed"], 0)
        row, = r["breakdown"]["detailed"]
        self.assertEqual((row["key"], row["n"]), ("unknown",1))

    def test_bad_grid_never_compared(self):
        self.snapshot(distance=1)
        with self.assertRaisesRegex(ValueError,"grade"):
            self.report()

    def test_cutoff_excludes_later_observations_and_empty_is_supported(self):
        self.snapshot()
        self.observe({0:1})
        self.assertEqual(self.report(at=END+2*H)["total"]["observations"], 0)
        r = self.report(at=audit.extremes.LAUNCH)
        self.assertEqual(r["total"]["opportunities"], 0)
        self.assertIsNone(r["total"]["mean_probability"])
        self.assertIn("0 pares válidos", audit.markdown(r))

    def test_false_runs_split_by_missing_hours_and_station(self):
        group = audit.Panel()
        for i,mm in enumerate((0,0,None,.1,1)):
            group.add("a", END+i*H, .30, mm)
        group.add("b",END,.3,0)
        r = group.result()
        self.assertEqual((r["n"],r["false_alarms"],r["false_runs"]), (5,4,3))
        self.assertEqual((r["false_hours"],r["false_sites"]), (3,2))
        self.assertAlmostEqual(r["mean_probability_bias"], .1)
        self.assertAlmostEqual(r["expected_over_observed"], 1.5)
