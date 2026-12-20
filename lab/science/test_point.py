"""A chance publicada pelo fornecedor tem limiar e escopo próprios."""
import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .. import collect, sources
from . import test_science as base
from .__main__ import main
from .point import POINT_PROBABILITY, markdown
from .report import evaluate_archive, labels


def targets(probability, mm, model="best_match", source="INMET", kind="hour"):
    forecasts = {"provider_probability": probability}
    obs = {"precipitation_mm": mm}
    return {k: (x, y, alarm) for k, x, y, alarm in labels(forecasts, obs, source, model, kind)}


class PointTests(TestCase):
    def test_strict_threshold_and_raw_probability(self):
        for y, event in [(0, 0), (.1, 0), (.11, 1), (.2, 1), (None, None), (-1, None)]:
            with self.subTest(y=y):
                self.assertEqual(targets(.45, y)[POINT_PROBABILITY], (.45, event, .30))
        for p in (False, None, -1, 1.01, 58, float("nan")):
            self.assertEqual(targets(p, .2)[POINT_PROBABILITY], (None, 1, .30))
        for p in (0, .30, 1):
            self.assertEqual(targets(p, 0)[POINT_PROBABILITY], (p, 0, .30))
        self.assertEqual(targets(.99, .11)["rain_ge_0.2mm"], (None, 0, .30))
        for model in ("ecmwf_ifs", "gfs_seamless", "ensemble_gfs_seamless"):
            self.assertNotIn(POINT_PROBABILITY, targets(.99, 2, model))
        for source, kind in (("NOAA-AWC", "instant"), ("INMET", "instant"), ("INMET", "wind")):
            self.assertNotIn(POINT_PROBABILITY, targets(.99, 2, source=source, kind=kind))
        for source in ("NOAA-GHCNh", "CEMADEN"):
            self.assertEqual(targets(.8, 0, source=source)[POINT_PROBABILITY], (.8, 0, .30))

    def test_networks_are_separate_and_only_complete_hours_count(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            end, hour = base.END, base.H
            site = next(p for p in sources.stations() if p["archive_id"])
            point = site["point_id"]
            def save(kind, rows, decision, name="01"):
                collect.save(folder/f"{kind}-{name}.json", kind, rows, [], [], decision,
                             panel=sources.STATIONS)
            f = dict(base.forecast("best_match", provider_probability=.3, precipitation_mm=6,
                                   temperature_c=23, wind_speed_kmh=12, gust_kmh=47), point_id=point)
            save("forecasts", [f], end-7*hour)
            save("forecasts", [f], end-hour/2, "02")
            obs = dict(base.observation(True, precipitation_mm=.1, temperature_c=25,
                                        wind_speed_kmh=16, gust_kmh=44),
                       interval_start=sources.iso(end-hour), point_id=point, wind_average_minutes=10)
            save("inmet", [obs], end+2*hour)
            gh = dict(obs, source="NOAA-GHCNh", model="GHCNh", station_id=site["archive_id"],
                      values={"precipitation_mm":.2})
            save("ghcnh", [gh], end+2*hour)
            report = evaluate_archive(folder, base.CUTOFF, train=True)
            rows = [r for r in report["scores"] if r["target"]==POINT_PROBABILITY]
            self.assertEqual(len(rows), 2)
            self.assertTrue(all(r["model"]=="best_match" and r["lead"]=="6-12h" for r in rows))
            first, second = sorted(rows, key=lambda r: r["source"])
            self.assertEqual((first["source"], second["source"]), ("INMET", "NOAA-GHCNh"))
            self.assertEqual((first["false_alarms"], second["hits"]), (1, 1))
            self.assertAlmostEqual(first["brier"], .09)
            self.assertAlmostEqual(second["brier"], .49)
            self.assertAlmostEqual(first["mean_probability_bias"], .3)
            self.assertAlmostEqual(second["mean_probability_bias"], -.7)
            for key in ("seasonal", "experiments"):
                self.assertNotIn(POINT_PROBABILITY, json.dumps(report[key]))
            text = markdown(report, "latest.json")
            self.assertIn("## INMET · stations.csv", text)
            self.assertIn("## NOAA-GHCNh · stations.csv", text)
            self.assertIn("0,0900 | 30,00", text)
            self.assertIn("0,4900 | -70,00", text)
            self.assertIn("Temperatura (°C) | 1/1 | 100,0% | 2,00 | -2,00", text)
            self.assertIn("Vento · 10 min (km/h) | 1/1 | 100,0% | 4,00 | -4,00", text)
            self.assertIn("Rajada ≥ 45 km/h | 1 | 0 | 1 | 0 | 0", text)

    def test_missing_probability_keeps_denominator(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            collect.save(root/"forecasts-01.json", "forecasts",
                         [base.forecast("best_match", precipitation_mm=0),
                          base.forecast("ecmwf_ifs", provider_probability=1)],
                         [], [], base.END-7*base.H)
            collect.save(root/"observations-01.json", "observations",
                         [base.observation(True, precipitation_mm=.2)], [], [], base.END+3*base.H)
            report = evaluate_archive(root, base.CUTOFF)
            row, = [r for r in report["scores"] if r["target"] == POINT_PROBABILITY]
            self.assertEqual((row["n"],row["forecasts"],row["observations"],row["opportunities"]),
                             (0,0,1,1))
            self.assertIsNone(row["brier"])
            self.assertIn("Chance ≥ 30% | 0 | — | — | — | —", markdown(report, "latest.json"))

    def test_cli_report_paths(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            root = Path(tmp)
            normal = ["lab.science", "--data", str(root), "--output", str(root/"latest.json")]
            with patch("sys.argv", normal+["--seasonal-output",str(root/"seasonal.md")]):
                main()
            self.assertTrue((root/"seasonal.md").exists())
            doc = root/"point.md"
            self.assertIn("Ainda não há oportunidades", doc.read_text(encoding="utf8"))
            self.assertIn("(latest.json)", doc.read_text(encoding="utf8"))
            with patch("sys.argv", normal+["--seasonal-output",str(doc)]), self.assertRaises(SystemExit):
                main()
            doc.write_text("conteúdo do diagnóstico",encoding="utf8")
            with patch("sys.argv", normal[:-1]+[str(root/"training.json"),"--train"]):
                main()
            self.assertEqual(doc.read_text(encoding="utf8"), "conteúdo do diagnóstico")
