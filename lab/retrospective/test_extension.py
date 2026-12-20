"""Regressões sem rede do calendário, das unidades e da separação de períodos."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from . import extension as ex, paired_alerts, study, wn_series as series, wn_annual
from .test_study import SITES, forecasts


def sites():
    return tuple(np.array([row[k] for row in SITES]) for k in ("station", "lat", "lon"))


def fixture():
    gfs = forecasts()
    gfs["init_time"] = np.array(["2024-01-01T00", "2025-01-06T00", "2026-01-05T00",
                                 "2026-07-06T00", "2026-09-07T00"], dtype="datetime64[h]")
    steps = gfs["init_time"].astype(int)
    gfs["rain_mm"] = np.zeros((len(steps), 3, 104), dtype="f4")
    obs = np.full((3, int(steps[-1]-steps[0])+97), np.nan)
    archive = {}
    for i, t in enumerate(steps):
        for h in (12, 48):
            obs[:, t-steps[0]+h] = [.2, 0., 7.]
            gfs["rain_mm"][i, :, h-1] = [2., 0., 1.]
            archive[t, h] = (np.array([1., .1, 2.]), np.array([3., 2., 7.]))
    return study.aligned(SITES, int(steps[0]), obs, gfs), archive


class SourceTests(unittest.TestCase):
    def test_coverage_and_end(self):
        items = list(series.calendar())
        self.assertEqual(len(items), 94)
        self.assertEqual(len(set(items)), 94)
        self.assertEqual(set(h for t,h in items), set(wn_annual.LEADS))
        self.assertTrue(all(t + np.timedelta64(h, 'h') < series.CUTOFF for t,h in items))
        self.assertTrue(all((int(t.astype(int))-study.TEST_START) % 168 == 0 for t,h in items))
        self.assertFalse(any(h == 24 for t,h in items))

    @unittest.skipUnless(importlib.util.find_spec('zstandard'), 'Dependência opcional da coleta')
    def test_zstandard_prefix_and_truncation(self):
        import zstandard as zstd
        rng = np.random.default_rng(43)
        data = rng.random((1801, 3600), dtype=np.float32) / np.float32(1000.)
        compressed = zstd.ZstdCompressor().compress(data.tobytes())
        y, x = np.array([570, 925]), np.array([2891, 3100])
        decoded = series.decode_prefix(compressed[:len(compressed)*56//100], y, x)
        np.testing.assert_allclose(decoded, data[y,x]*1000, rtol=2e-7)
        with self.assertRaises(ValueError):
            series.decode_prefix(compressed[:512], y, x)
        with self.assertRaises(ValueError):
            series.decode_prefix(zstd.ZstdCompressor().compress(b"wrong"), y, x)

    def test_export_pairing_and_rejections(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"week.npz"
            schedule = sorted(series.calendar())[:2]
            series.export(out, sites(), {k:np.zeros((2,3)) for k in schedule})
            self.assertEqual(len(ex.series(out, SITES, False)), 2)
            with np.load(out, allow_pickle=False) as stored:
                copy = dict(stored)
            for field, invalid in (("snapshot_id","wrong"), ("grid_lon", copy["grid_lon"]+.1),
                                   ("lead_hour",[12,12]), ("lead_hour",[12,24]), ("duration_h",6),
                                   ("rain_mm", -np.ones((2,3))), ("station",copy["station"][::-1])):
                np.savez(out, **{**copy, field:invalid})
                with self.assertRaises(ValueError):
                    ex.series(out, SITES, False)

    def test_offline_uses_cache_only(self):
        with TemporaryDirectory() as tmp, patch.object(series, "open_archive") as connect:
            with patch.object(series.wn3, "stations", return_value=sites()):
                with self.assertRaises(ValueError):
                    series.collect(None,Path(tmp),Path(tmp)/"none",offline=True)
            connect.assert_not_called()

    def test_scale_and_time_must_match(self):
        def layout(name, **attrs):
            return type(name, (), attrs)()
        codecs = [layout('ScaleOffset', scale=3.6, offset=0),
                  layout('BytesCodec', endian='little'), layout('ZstdCodec')]
        rate = SimpleNamespace(metadata=SimpleNamespace(codecs=codecs),dtype=np.dtype("<f4"))
        steps = 3600*np.arange(1,361)
        series.check_layout(rate,steps)
        with self.assertRaises(ValueError):
            series.check_layout(rate,steps-3600)
        codecs[0].scale = 1.
        with self.assertRaises(ValueError):
            series.check_layout(rate,steps)


class StudyTests(unittest.TestCase):
    def test_join_rejects_missing_and_bad_leads(self):
        full, maps = fixture()
        key = min(maps)
        maps[key][0][0] = np.nan
        maps[key][1][1] = np.nan
        del maps[max(maps)]
        rows = ex.pairs(full, maps)
        self.assertEqual(len(rows["y"]), 25)
        first = (rows["init"] == key[0]) & (rows["lead"] == key[1])
        self.assertEqual(rows["site"][first].tolist(), [2])
        self.assertTrue(np.all(rows["init"] + rows["lead"] == rows["end"]))
        self.assertTrue(np.isfinite(rows["wn3"]).all())

    def test_freeze_before_test_and_regions(self):
        full, maps = fixture()
        rows = ex.pairs(full, maps)
        tr, te = ex.masks(rows)
        self.assertFalse((tr & rows["held"]).any())
        old = ex.predictions(rows,tr,te,.2)
        rows["y"][~tr] = 100.
        for k, result in ex.predictions(rows,tr,te,.2).items():
            np.testing.assert_array_equal(result, old[k])
        with self.assertRaises(ValueError):
            ex.predictions(rows,tr|te,te,.2)
        with self.assertRaises(ValueError):
            ex.predictions(rows,~te,te,.2)

    def test_observed_denominators_and_later_cut(self):
        full, maps = fixture()
        p = ex.pairs(full,maps)
        tr, te = ex.masks(p)
        model = {str(level):study.fit(p,tr,level) for level in study.LEVELS}
        report = ex.summary(p,model,p["y"],np.ones(3,bool))
        self.assertEqual(report["coverage"]["train"]["n"],8)
        e = report["events"]["0.2"]
        self.assertEqual([e[k]["n"] for k in ("all","primary","after_release","reserved")],
                         [18,12,6,4])
        self.assertEqual(e["match_history"]["n"],4)
        self.assertEqual(e["primary"],e["screen"])
        self.assertEqual(e["primary"]["base"],e["frozen_primary"]["base"])

    def test_frozen_setting_is_based_on_scores_only(self):
        b = np.array([.3,.1,.4,.01])
        c = np.array([.6,.39,.5,.1])
        rule = ex.matched_cutoff(b,c)
        self.assertEqual(rule,dict(cutoff=.4,n=4,base_alerts=2,combo_alerts=2))
        r = paired_alerts.evaluate(np.array([True,False,True,False]), b,c, np.zeros(4,int),
                                   np.ones(4,int),np.arange(4),candidate_cutoff=rule['cutoff'])
        self.assertEqual(r["combo"]["false"],0)
        self.assertEqual(r["base"]["hits"],2)

    def test_july_rain_cannot_clear_january_zero_flag(self):
        obs = np.zeros((3,ex.JULY-study.FIT_END+10))
        obs[0,-1] = 5.
        obs[1,0] = 1.
        obs[2,:] = np.nan
        self.assertEqual(ex.early_screen(obs,study.FIT_END).tolist(), [False, True, True])
