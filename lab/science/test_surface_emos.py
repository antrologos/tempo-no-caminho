"""Ensaios sintéticos de EMOS sem rede ou serviços proprietários."""
from datetime import datetime, timezone
import json
from math import erf, sqrt
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from .. import collect, sources
from .archive import HOUR, MODELS
from .metrics import crps
from .surface import Surface
from . import surface_emos as ev
from . import surface_emos_math as model
from . import surface_emos_scores as scores


CUT = datetime(2026, 12, 20, 9, tzinfo=timezone.utc)
T = "temperature_c"


class Distribution(TestCase):
    def test_crps_integral_and_gradient(self):
        # Integração independente de (F - 1{x >= y})², com massas nos limites.
        for y, m, s, limits in [(20, 18, 2, (None, None)), (0, -1, 2, (0, None)),
                                (7, 2, 3, (0, None)), (100, 101, 4, (0, 100)),
                                (50, 45, 40, (0, 100))]:
            def fn(mu, sd):
                return model.gaussian(np.array([y]), np.array([mu]), np.array([sd]), limits)
            value, dm, ds = fn(m, s)
            h = 1e-5
            self.assertAlmostEqual(float(dm[0]), float((fn(m+h, s)[0]-fn(m-h, s)[0])[0]/(2*h)), places=6)
            self.assertAlmostEqual(float(ds[0]), float((fn(m, s+h)[0]-fn(m, s-h)[0])[0]/(2*h)), places=6)
            lo = limits[0] if limits[0] is not None else m-12*s
            hi = limits[1] if limits[1] is not None else m+12*s
            area = 0.
            for a, b, indicator in ((lo, y, 0), (y, hi, 1)):
                dx = (b-a)/5000
                for i in range(5000):
                    p = .5*(1+erf((a+(i+.5)*dx-m)/(s*sqrt(2))))
                    area += dx*(p-indicator)**2
            self.assertAlmostEqual(float(value[0]), area, places=5)

    def test_physical_support_and_mass_at_threshold(self):
        zero = np.zeros(2)
        mu = np.array([0., 100.])
        for sd in (zero, np.ones(2)):
            _, lo, hi, _ = scores.normal("relative_humidity_pct", mu, mu, sd)
            self.assertTrue((lo >= 0).all() and (hi <= 100).all())
            self.assertEqual(scores.normal("wind_speed_kmh", mu, mu, sd)[1][0], 0)
        np.testing.assert_array_equal(scores.exceed(mu, zero, 0, -1), [1, 0])
        np.testing.assert_array_equal(scores.exceed(mu, zero, 100, 1), [0, 1])
        np.testing.assert_array_equal(scores.normal(T, mu, mu+2, zero)[0], [2, 2])

    def test_excludes_best_match_and_rejects_degenerate_training(self):
        rng = np.random.default_rng(543)
        x = rng.normal(21, 1, (300, 5))
        y = 2 + x[:, :4].mean(axis=1) + rng.normal(0, .5, 300)
        theta = model.fit(T, x, y)
        self.assertIsNotNone(theta)
        self.assertLess(np.abs(model.predict(x, theta)[0]-y).mean(), .6)
        x[:, -1] = 1000
        self.assertEqual(theta, model.fit(T, x, y))
        self.assertIsNone(model.fit(T, x*0, y))
        self.assertIsNone(model.fit(T, x, y*0))

    def test_equal_pairs_raw_interval_and_extremes(self):
        # Quatro membros equiprováveis. O quinto é o controle.
        theta = dict(a=0., b=1., c=4., d=0.)
        xs = (10., 15., 20., 35., 30.)
        row = ev.Pair("A", "Sul", CUT, CUT+HOUR, CUT+2*HOUR, xs, 35.)
        summary = scores.summarize("gust_kmh", [("d", False, [row], theta)], {"opportunities": 2, "paired": 1})
        raw = summary["distribution"]["raw"]
        self.assertAlmostEqual(raw["crps"], crps(xs[:4], 35.))
        self.assertEqual((raw["coverage"], raw["width"]), (1., 25.))
        self.assertEqual(summary["typical"]["best_match"]["mae"], 5.)
        alarm = summary["extremes"]["≥35"]
        self.assertIn("few_extremes_or_non_events", alarm["limitations"])
        self.assertEqual(alarm["controls"]["envelope"]["hits"], 1)
        self.assertEqual(alarm["controls"]["raw"]["misses"], 1)
        self.assertEqual(alarm["controls"]["emos"]["misses"], 1)
        self.assertEqual(alarm["controls"]["raw"]["brier"], .75**2)
        self.assertIsNone(summary["extremes"]["≥45"]["controls"]["emos"]["miss_rate"])
        self.assertEqual(summary["closed_only"]["n"], 0)
        self.assertIsNone(summary["delta_crps"]["raw"]["leave_one_closed_day_out"])

    def test_extreme_support_is_separate_from_central_support(self):
        groups = []
        for day in range(14):
            cut = CUT + day*ev.DAY
            rows = [ev.Pair(str(i), "Sul", cut, cut + hour*HOUR, cut + hour*HOUR,
                            (14, 25, 30, 40, 25), 35 if i == 0 else 25)
                    for i in range(20) for hour in range(1, 7)]
            groups.append((str(day), True, rows, dict(a=0., b=1., c=.01, d=1.)))
        r = scores.summarize("gust_kmh", groups, dict(opportunities=1680, paired=1680))
        self.assertFalse(r["limitations"])
        self.assertFalse(r["extremes"]["≥35"]["limitations"])
        self.assertIn("few_extremes_or_non_events", r["extremes"]["≥45"]["limitations"])
        self.assertEqual(r["closed_only"]["n"], 1680)
        self.assertEqual(r["closed_days"], 14)
        self.assertEqual(r["by_region"]["Sul"]["n"], 1680)
        self.assertIsNotNone(r["delta_crps"]["raw"]["leave_one_closed_day_out"])
        json.dumps(r, allow_nan=False)

    def test_warning_threshold_inclusive_and_low_humidity(self):
        result = scores.table(np.array([True, False]), np.array([.30, .31]), True)
        self.assertEqual((result["hits"], result["false_alarms"]), (1, 1))
        r = ev.Pair("B", "Sul", CUT, CUT+HOUR, CUT+HOUR, (29, 55, 50, 51, 45), 30)
        group = ("d", True, [r], dict(a=0., b=1., c=.5, d=0.))
        h = scores.summarize("relative_humidity_pct", [group], {"opportunities": 1, "paired": 1})
        warn = h["extremes"]["≤30"]["controls"]
        self.assertEqual((warn["envelope"]["hits"], warn["median"]["misses"]), (1, 1))


class Chronology(TestCase):
    def test_anchor_and_exclusive_cuts(self):
        self.assertEqual(list(ev.windows(CUT))[-1], (CUT-ev.DAY, CUT))
        self.assertEqual(list(ev.windows(CUT+HOUR))[-1], (CUT, CUT+HOUR))
        self.assertEqual(list(ev.windows(CUT-HOUR))[-1], (CUT-ev.DAY, CUT-HOUR))
        with self.assertRaises(ValueError):
            ev.evaluate(None, CUT.replace(tzinfo=None))

    def test_revisions_earlier_later_and_withdrawn(self):
        valid = CUT-3*HOUR
        history = {("A", valid): [(CUT-2*HOUR, 1, {T: 15}), (CUT-HOUR, 0, {T: 25}),
                                 (CUT, 2, {T: 21}), (CUT+HOUR, 2, {})]}
        latest = {("A", valid, T): (valid-HOUR, "Sul", (13, 15, 12, 14, 13))}
        def readings(limit):
            groups, _ = ev.select(latest, ev.snapshot(history, limit), CUT-ev.DAY, limit)
            return [r.y for r in groups[T]]
        self.assertEqual(readings(CUT), [15])
        self.assertEqual(readings(CUT+HOUR), [21])
        self.assertEqual(readings(CUT+2*HOUR), [])

    def test_latest_missing_and_prospective_intervals(self):
        valid = CUT+2*HOUR
        s = Surface()
        frame = {m: {T: 18, "gust_kmh": 45, "wind_speed_kmh": 30} for m in MODELS}
        s.capture("A", valid, "Sul", valid-HOUR, frame)
        s.capture("A", valid, "Sul", valid-HOUR/6, frame)
        s.capture("A", valid, "Sul", valid-HOUR/10, dict(frame, best_match={}))
        hist = {("A", valid): (valid+HOUR, 0, {T: 20, "gust_kmh": 25, "wind_speed_10min_kmh": 20})}
        pairs, n = ev.select(s.latest, hist, CUT, CUT+4*HOUR)
        self.assertEqual(n[T]["complete"], 0)
        self.assertEqual(pairs["gust_kmh"][0].decision, valid-HOUR)
        self.assertEqual(pairs["wind_speed_kmh"][0].decision, valid-HOUR/6)
        self.assertFalse(ev.select(s.latest, hist, valid, valid+4*HOUR)[0])
        self.assertFalse(ev.select(s.latest, hist, CUT, valid+HOUR)[0])

    def test_valid_at_cutoff_long_lead_and_delayed_observation(self):
        # Uma decisão no dia anterior dá origem a uma previsão válida às 09h.
        # A observação chega 47h depois. Uma revisão às 48h já não reabre o teste.
        valid = CUT+24*HOUR
        latest = {("A", valid, T): (CUT, "Sul", (1, 2, 3, 4, 5))}
        obs = {("A", valid): [(valid+47*HOUR, 0, {T: 8}), (valid+48*HOUR, 1, {T: 9})]}
        limit = valid+49*HOUR
        view = ev.snapshot(obs, limit, verification=True)
        self.assertEqual(view["A", valid][2][T], 8)
        self.assertEqual(ev.snapshot(obs, limit)["A", valid][2][T], 9)
        rows, _ = ev.select(latest, view, CUT, valid, verify_until=limit)
        self.assertEqual(rows[T][0].y, 8)
        self.assertFalse(ev.select(latest, view, valid, valid+ev.DAY, verify_until=limit)[0])
        self.assertFalse(ev.select(latest, view, CUT, valid)[0])
        self.assertFalse(ev.select(latest, view, CUT, valid, verify_until=valid+47*HOUR)[0])

    def test_learning_never_reads_later_measurements(self):
        latest, obs = {}, {}
        rng = np.random.default_rng(27)
        for h in range(-16, 4):
            valid = CUT+h*HOUR
            for i in range(20):
                x = tuple(rng.normal(24, 2, 5))
                latest[i, valid, T] = valid-HOUR, "Sul", x
                obs[i, valid] = [(valid, 0, {T: float(x[0])})]
        def run():
            with patch.object(ev, "load", return_value=(latest, obs, "hash")):
                return ev.evaluate(Path("."), CUT+4*HOUR)
        original = run()
        # A decisão na hora anterior ao corte, com validade no corte, fica fora do teste.
        self.assertEqual(original["fields"][T]["n"], 60)
        first = original["folds"][-1]["fields"][T]
        self.assertEqual(first["train"]["pairs"], 320)
        for key in obs:
            if key[1] < CUT:
                obs[key].append((CUT, 1, {T: 5.}))
            else:
                obs[key] = [(key[1], 0, {T: 1.})]
        other = run()
        self.assertEqual(first["parameters"], other["folds"][-1]["fields"][T]["parameters"])
        self.assertNotEqual(original["fields"][T]["typical"], other["fields"][T]["typical"])
        self.assertFalse(other["publish_allowed"])
        json.dumps(other, allow_nan=False)


class Archive(TestCase):
    def test_horizon_cannot_be_overwritten_by_a_recent_forecast(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            point = sources.stations()[0]
            valid = CUT+24*HOUR
            for lead in (72, 24, 6, 1):
                decision = valid-lead*HOUR
                rows = [dict(sources.location(point), quality="ok", values={T: lead/2},
                             duration_minutes=60, interval_start=sources.iso(valid-HOUR),
                             kind="forecast", source="open-meteo", valid_at=sources.iso(valid),
                             model=m, retrieved_at=sources.iso(decision)) for m in MODELS]
                collect.save(root/f"forecasts-gauges-{lead}.json", "forecasts",
                             rows, [], [], decision, panel=sources.STATIONS)
            report = ev.evaluate(root, valid+HOUR)
            self.assertEqual(report["fields"][T]["inventory"]["opportunities"], 1)
            for horizon in ev.HORIZONS:
                self.assertEqual(report["horizons"][horizon]["fields"][T]["inventory"]["opportunities"], 1)
            self.assertIn("Pares / todas as oportunidades", ev.markdown(report))
            self.assertIn("24h+", ev.markdown(report))

    def test_archive_and_short_sample(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertEqual(ev.evaluate(root, CUT)["fields"][T]["n"], 0)
            point = sources.stations()[0]
            valid = CUT+HOUR
            values = {T: 18, "wind_speed_kmh": 30}
            meta = dict(quality="ok", duration_minutes=60, interval_start=sources.iso(CUT), values=values)
            rows = [dict(sources.location(point), **meta, kind="forecast", source="open-meteo",
                         valid_at=sources.iso(valid), model=m, retrieved_at=sources.iso(CUT)) for m in MODELS]
            collect.save(root/"forecasts-gauges-09.json", "forecasts", rows, [], [], CUT, panel=sources.STATIONS)
            ob = sources.station_record(point, "INMET", point["wmo_id"], point["latitude"], point["longitude"],
                                        point["altitude_m"], valid, valid)
            ob.update(**meta, model="automatic", distribution="WIS2", bufr_update_sequence=0)
            collect.save(root/"inmet-wis2-10.json", "inmet", [ob], [], [], valid, panel=sources.STATIONS)
            report = ev.evaluate(root, valid+HOUR)
            fields = report["folds"][-1]["fields"]
            self.assertEqual(fields[T]["test"]["paired"], 1)
            self.assertEqual(fields["wind_speed_kmh"]["test"]["paired"], 0)
            self.assertEqual(fields[T]["status"], "short_train")
            self.assertIn("insuficiente", ev.markdown(report))
            ob.update(bufr_update_sequence=1, wind_average_minutes=10, quality_flags={"flag": 1})
            collect.save(root/"inmet-wis2-11.json", "inmet", [ob], [], [], valid+HOUR, panel=sources.STATIONS)
            after = ev.evaluate(root, valid+2*HOUR)
            self.assertEqual(after["folds"][-1]["fields"][T]["test"]["paired"], 0)
            self.assertEqual(after["counts"]["rejected_instrument"], 1)
            self.assertEqual(ev.evaluate(root, valid+HOUR), report)
            (root/"forecasts-gauges-09.jsonl.gz").write_bytes(b"")
            with self.assertRaises(ValueError):
                ev.evaluate(root, valid+HOUR)
