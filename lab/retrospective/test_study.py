"""Ensaios locais com previsões e pluviômetros sintéticos."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from . import study as s


# A segunda estação só tem histórico em 2024. A terceira está em área reservada.
SITES = [dict(station=code, lat=-18., lon=lon, region="SE")
         for code, lon in (("A101", -45.), ("A102", -46.), ("A103", -50.))]
DATES = np.array(["2024-01-01T00", "2025-01-06T00", "2026-01-05T00"], dtype="datetime64[h]")


def forecasts(model="GFS"):
    step = 1 if model == "GFS" else 6
    lead = np.arange(1, 105) if step == 1 else np.array([12, 18])
    lat, lon = (np.array([site[k] for site in SITES]) for k in ("lat", "lon"))
    return dict(model=model, duration_h=step, station=np.array([v["station"] for v in SITES]),
                init_time=DATES, lead_hour=lead, lat=lat, lon=lon, grid_lat=lat, grid_lon=lon,
                rain_mm=np.zeros((len(DATES), len(SITES), len(lead)), dtype=np.float32))


def sample():
    gfs, gefs = forecasts(), forecasts("GEFS")
    origin = int(DATES[0].astype(int))
    offsets = DATES.astype(int) - origin
    obs = np.full((3, offsets[-1] + 97), np.nan, dtype=np.float32)
    lead = np.array([7, 8, 12, 13])
    for offset in offsets:
        obs[:, offset + lead] = [0., .2, 6., 1.]
    obs[1, offsets[1] + lead] = np.nan
    gfs["rain_mm"][:, :, lead - 1] = [0., 0., 1., 6.]
    gefs["rain_mm"][:, :, 0] = 12.
    gefs["rain_mm"][:, :, 1] = np.nan
    return s.aligned(SITES, origin, obs, gfs, gefs)


class AlignmentTests(unittest.TestCase):
    def test_gauges_preserve_gaps_but_reject_changed_axes(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "stations.csv").write_text(
                "station,lat,lon,region\nA101,-18,-45,SE\nA102,-18,-46,SE\n", encoding="utf8")
            end = (int(DATES[0].astype(int)) + np.arange(3)) * 3600
            mm = np.array([[0., np.nan, 6.], [1., 2., 3.]], dtype=np.float32)
            raw = dict(station=["A101", "A102"], end=end, mm=mm)
            path = folder / "gauges.npz"
            np.savez(path, **raw)
            _, origin, loaded = s.load_gauges(folder)
            self.assertEqual(origin, int(DATES[0].astype(int)))
            np.testing.assert_equal(loaded, mm)
            for field, bad in (("station", ["A102", "A101"]), ("end", end + 1),
                               ("end", end[[0, 2, 2]]), ("mm", mm.T), ("mm", -mm)):
                with self.subTest(field=field), self.assertRaises(ValueError):
                    np.savez(path, **dict(raw, **{field: bad}))
                    s.load_gauges(folder)

    def test_forecast_requires_the_right_duration_station_order_and_grid(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp, "forecast.npz")
            for model in ("GFS", "GEFS"):
                data = forecasts(model)
                np.savez(path, **data)
                s.forecast(path, SITES, model)
                for field, bad in (("duration_h", 6 if model == "GFS" else 1),
                                   ("station", data["station"][::-1]),
                                   ("grid_lon", data["grid_lon"] + .25),
                                   ("init_time", DATES[[0, 0, 2]]),
                                   ("lead_hour", data["lead_hour"][::-1])):
                    with self.subTest(model=model, field=field), self.assertRaises(ValueError):
                        np.savez(path, **dict(data, **{field: bad}))
                        s.forecast(path, SITES, model)

    def test_end_of_hour_does_not_wrap_or_fill_gaps(self):
        obs = np.array([[0., np.nan, 8.], [3., 7., 0.]])
        result = s.match_observations(obs, 100, np.array([99, 100, 101, 102, 103]))
        np.testing.assert_equal(result, [[np.nan, 0, np.nan, 8, np.nan],
                                         [np.nan, 3, 7, 0, np.nan]])

    def test_exact_leads_and_neighbours_only_from_same_forecast(self):
        gfs = forecasts()
        gfs["rain_mm"][0, 0, np.array([5, 7, 8, 10, 96, 98]) - 1] = [3, 1, np.nan, 20, 2, 9]
        obs = np.full((3, 100), np.nan)
        obs[0, [6, 7, 8, 96, 97]] = [50, 8, 80, 0, 90]
        origin = int(DATES[0].astype(int))
        p = s.aligned(SITES, origin, obs, gfs)
        np.testing.assert_equal(p["lead"], [7, 96])
        np.testing.assert_equal(p["end"], [origin + 7, origin + 96])
        np.testing.assert_equal(p["y"], [8, 0])
        np.testing.assert_equal(p["rain"], [1, 2])
        np.testing.assert_equal(p["near"], [np.nan, 9])
        self.assertTrue(np.isnan(p["gefs"]).all())
        # Revisar a medição só pode mudar a variável de resposta.
        obs[0, 7] = 0.
        obs[0, 96] = 30.
        changed = s.aligned(SITES, origin, obs, gfs)
        self.assertFalse(np.array_equal(p["y"], changed["y"]))
        for name in p.keys() - {"y"}:
            np.testing.assert_equal(p[name], changed[name], err_msg=name)

    def test_gefs_is_a_six_hour_predictor_from_the_matching_run(self):
        gfs, gefs = forecasts(), forecasts("GEFS")
        origin = int(DATES[0].astype(int))
        gap = int(DATES[1].astype(int)) - origin
        obs = np.full((3, gap + 20), np.nan)
        obs[0, 7:20] = 0.
        obs[0, gap + 7] = 1.
        gefs["rain_mm"][0, 0] = [12., 30.]
        # Ausência da segunda rodada não autoriza buscar outra data.
        gefs["init_time"] = DATES[[0, 2]]
        gefs["rain_mm"] = gefs["rain_mm"][[0, 2]]
        p = s.aligned(SITES, origin, obs, gfs, gefs)
        np.testing.assert_equal(p["gefs"], [12.] * 6 + [30.] * 6 + [np.nan, np.nan])
        self.assertEqual(int(p["run"][-1] - p["run"][0]), gap // 168)
        self.assertEqual(len(set(zip(p["site"], p["end"]))), len(p["end"]))


class StudyTests(unittest.TestCase):
    def test_train_uses_end_and_test_uses_initialisation(self):
        self.assertTrue(s.reserved(-17.25, -49.25))
        self.assertTrue(s.reserved(-18., -50.))
        self.assertFalse(s.reserved(-18., -45.))
        end = np.array([s.FIT_END - 1, s.FIT_END, s.FIT_END - 1,
                        s.TEST_START + 6, s.TEST_START + 7, s.TEST_START + 7])
        p = dict(end=end, lead=np.full(6, 7), held=np.array([False, False, True, False, False, True]))
        train, temporal, spatial = s.masks(p)
        np.testing.assert_equal(np.flatnonzero(train), [0])
        np.testing.assert_equal(np.flatnonzero(temporal), [4])
        np.testing.assert_equal(np.flatnonzero(spatial), [5])

    def test_temporal_requires_both_histories_and_gefs_uses_common_pairs(self):
        p = sample()
        for extra, n in ((False, 4), (True, 3)):
            report, models = s.evaluate(p, extra=extra)
            self.assertEqual(report["status"], "ok")
            self.assertEqual((report["train"], report["train12"]), (3 * n, n))
            self.assertEqual((report["sites_train"], report["sites_train12"]), (2, 1))
            for key, groups in report["events"].items():
                if extra:
                    self.assertEqual(models[key]["without_gefs"]["n"], 3 * n)
                for subset in ("temporal", "spatial"):
                    group = groups[subset]
                    self.assertEqual(group["stations"], 1)
                    for result in group["summary"].values():
                        self.assertEqual(result["n"], n)
                        self.assertEqual(result["wet"], n - 1 if float(key) == .2 else 1)

    def test_no_temporal_score_if_only_older_stations_reappear(self):
        p = sample()
        retained = (p["end"] < s.TEST_START) | (p["site"] != 0)
        report, models = s.evaluate(s.select(p, retained))
        self.assertEqual(report["status"], "no_temporal_overlap")
        self.assertEqual(models, {})

    def test_excluded_labels_do_not_change_models(self):
        p = sample()
        train, _, _ = s.masks(p)
        before, models = s.evaluate(p)
        p["y"][~train] = 0.
        after, changed = s.evaluate(p)
        self.assertEqual(changed, models)
        self.assertNotEqual(before["events"], after["events"])
        p["gefs"][:] = np.nan
        report, models = s.evaluate(p, extra=True)
        self.assertEqual(report["status"], "insufficient")
        self.assertEqual(models, {})

    def test_empirical_bayes_and_unseen_volume_fallback(self):
        p = sample()
        train, _, _ = s.masks(p)
        recent = train & (p["end"] >= s.SHORT_START)
        models = [s.fit(p, recent, threshold) for threshold in (.2, 6.)]
        ordinary, heavy = models
        self.assertEqual((ordinary["n"], ordinary["events"], heavy["events"]), (4, 3, 1))
        self.assertAlmostEqual(ordinary["p0"], 4 / 6)
        test = s.select(p, recent)
        test["rain"][-1] = 22.
        volume = s.predict(test, ordinary, depth=1)
        self.assertAlmostEqual(volume[0], (1 + 30 * (4 / 6)) / 32)
        rain, storm = [s.predict(test, model) for model in models]
        self.assertAlmostEqual(rain[-1], ordinary["p0"])
        self.assertTrue(np.all((0 <= storm) & (storm <= rain) & (rain <= 1)))
        with self.assertRaises(ValueError):
            s.fit(p, np.zeros_like(train), .2)

    def test_alert_includes_equality_and_intervals_use_paired_blocks(self):
        y = np.array([True, False, False, True])
        score = s.score(y, np.array([.30, .30, 0., .29]))
        for field in ("hits", "false", "correct_dry", "misses"):
            self.assertEqual(score[field], 1)
        self.assertAlmostEqual(score["brier"], (.7**2 + .3**2 + .71**2) / 4)
        self.assertIsNone(s.intervals(y, 1. - y, y.astype(float), np.arange(4)))
        interval = s.intervals(np.tile(y, 4), np.tile(1. - y, 4),
                               np.tile(y.astype(float), 4), np.arange(16))
        self.assertEqual(interval["blocks"], 4)
        self.assertEqual(interval["delta_brier"], [-1., -1.])
        self.assertEqual(interval["delta_false_per_1000"], [-500., -500.])
        self.assertEqual(interval["delta_misses_per_1000"], [-500., -500.])
