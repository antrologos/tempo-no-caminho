"""Pareamento mundial e relatório de 30 dias. Nenhum teste acessa a NOAA."""
from datetime import datetime, timedelta
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import sources as s, world
from .collect import HOUR, encode


TARGET = datetime(2027, 1, 10, 17, tzinfo=s.UTC)
MIN = timedelta(minutes=1)
SEC = timedelta(seconds=1)
STATIONS = {
    "SBRJ": (-22.91, -43.16, 3, "BR"),
    "SBGR": (-23.44, -46.47, 750, "BR"),
    "LFPG": (49.01, 2.55, 119, "FR"),
    "FAOR": (-26.14, 28.24, 1694, "ZA"),
    "KJFK": (40.64, -73.78, 4, "US"),
}
GFS = {"SBRJ": [23, 9, 999.9, 4], "SBGR": [20, 1, 999.9, 5],
       "LFPG": [35, 20, 1000, 9], "FAOR": [-1, 14, 1000, 3],
       "KJFK": [5, 10, 8000, 1]}
OBS = {"SBRJ": [20, None, True], "SBGR": [None, 0, False],
       "LFPG": [None, None, True], "FAOR": [0, 10, False]}


def source(target, published=None):
    lead = 12 + target.hour % 6
    return dict(cycle=s.iso(target-lead*HOUR), lead_hours=lead, valid_at=s.iso(target),
                last_modified=s.iso(published or target-7*HOUR))


class World(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.metar = self.patch_snapshot(world.world_metar)
        self.gfs = self.patch_snapshot(world.world_gfs)

    def patch_snapshot(self, module):
        p = patch.object(module, "snapshot")
        self.addCleanup(p.stop)
        return p.start()

    def capture(self, target=TARGET, *, readings=OBS, offsets=None, published=None):
        generated = target + 30*MIN
        obs = {icao: [int((target+(offsets or {}).get(icao, 0*MIN)).timestamp()), *values]
               for icao, values in readings.items()}
        self.metar.return_value = STATIONS, obs, {"generated_at": s.iso(generated)}
        self.gfs.side_effect = lambda cycle, valid, points: (
            {icao: GFS[icao] for icao in points}, source(valid, published))
        return world.capture(self.root, generated)

    def test_latest_threshold_and_variable_denominators(self):
        result = world.report(self.root, self.capture())
        self.assertEqual((result["catalogue"], result["recent"]), (5, 4))
        self.assertEqual(result["latest"], result["summary"])
        latest = result["latest"]
        self.assertEqual((latest["pairs"], latest["sites"], latest["countries"]), (4, 4, 3))
        # 0 °C e vento calmo entram, ausência não é substituída por zero.
        self.assertEqual((latest["temp_c"], latest["mae_temp_c"]), (2, 2))
        self.assertEqual((latest["wind_kmh"], latest["mae_wind_kmh"]), (2, 2.5))
        france = result["countries"]["FR"]
        self.assertIsNone(france["mae_temp_c"])
        self.assertIsNone(france["mae_wind_kmh"])
        # Na previsão, 999,9 m é evento e 1.000 m já está fora do evento.
        self.assertEqual(latest["visibility"], 4)
        self.assertEqual([latest[k] for k in ("hits", "false_alarms", "misses", "correct_negatives")],
                         [1, 1, 1, 1])
        self.assertEqual(france["misses"], 1)
        self.assertEqual(result["countries"]["ZA"]["correct_negatives"], 1)
        self.assertIn("| FR | 1 | 1 | — | — | 1 |", world.markdown(result))

    def test_rolling_60_half_days_deduplicate_sites_not_pairs(self):
        self.capture(TARGET-60*12*HOUR, readings={"KJFK": [-30, 20, False]})
        self.capture(TARGET-59*12*HOUR, readings={"SBRJ": [18, None, None]})
        latest = self.capture()
        result = world.report(self.root, latest)
        total = result["summary"]
        self.assertEqual(result["batches"], 2)
        self.assertEqual(set(result["countries"]), {"BR", "FR", "ZA"})
        self.assertEqual((total["pairs"], total["sites"], total["countries"]), (5, 4, 3))
        self.assertEqual((total["temp_c"], total["mae_temp_c"]), (3, 3))
        self.assertEqual((total["wind_kmh"], total["visibility"]), (2, 4))
        self.assertEqual(result["latest"]["pairs"], 4)
        br = result["countries"]["BR"]
        self.assertEqual((br["sites"], br["pairs"], br["mae_temp_c"]), (2, 3, 4))
        self.assertEqual(result["last_sha256"], s.digest(latest.read_bytes()))

    def test_quarter_hour_is_inclusive_in_both_directions(self):
        offsets = {"SBRJ": -15*MIN, "SBGR": 15*MIN,
                   "LFPG": -15*MIN-SEC, "FAOR": 15*MIN+SEC}
        batch = world.load(self.capture(offsets=offsets))
        self.assertEqual({row[0] for row in batch["pairs"]}, {"SBRJ", "SBGR"})
        cycle, target, points = self.gfs.call_args.args
        self.assertEqual((cycle, target), (TARGET-17*HOUR, TARGET))
        self.assertEqual(set(points), {"SBRJ", "SBGR"})

    def test_no_eligible_observation_does_not_query_gfs(self):
        with self.assertRaises(ValueError):
            self.capture(readings={"SBRJ": OBS["SBRJ"]}, offsets={"SBRJ": 16*MIN})
        self.gfs.assert_not_called()
        self.assertFalse(list(self.root.rglob("*.gz")))

    def test_gfs_must_have_been_published_in_time(self):
        for published in (TARGET+HOUR, TARGET-6*HOUR+SEC, TARGET-17*HOUR):
            with self.subTest(published=published), self.assertRaises(ValueError):
                self.capture(published=published)
            self.assertFalse(list(self.root.rglob("*.gz")))
        self.assertTrue(self.capture(published=TARGET-6*HOUR).exists())

    def test_one_snapshot_per_half_day_utc(self):
        first = self.capture()
        before = first.read_bytes()
        self.assertEqual(world.capture(self.root, TARGET.replace(hour=23, minute=59)), first)
        self.metar.assert_called_once()
        self.gfs.assert_called_once()
        self.assertEqual(first.read_bytes(), before)
        second = self.capture(TARGET+7*HOUR)
        self.assertNotEqual(first, second)
        self.assertEqual(self.gfs.call_count, 2)
        self.assertEqual(world.report(self.root, second)["batches"], 2)

    def test_revalidate_stored_pairs_and_provenance(self):
        path = self.capture()
        original = path.read_bytes()
        for defect in ("duplicate", "timestamp", "visibility", "distance", "publication"):
            path.write_bytes(original)
            batch = world.load(path)
            row = batch["pairs"][0]
            if defect == "duplicate":
                batch["pairs"][1] = row.copy()
            elif defect == "timestamp":
                row[5] = int((TARGET-15*MIN-SEC).timestamp())
            elif defect == "visibility":
                row[8] = 1
            elif defect == "distance":
                row[12] = 19.8
            else:
                batch["gfs"]["last_modified"] = s.iso(TARGET)
            path.write_bytes(gzip.compress(encode(batch)))
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                world.report(self.root, path)
        path.write_bytes(original[:-8])
        with self.assertRaises((OSError, EOFError, ValueError)):
            world.report(self.root, path)

    def test_copied_snapshot_does_not_double_count_a_window(self):
        first = self.capture(TARGET-12*HOUR)
        last = self.capture()
        first.write_bytes(last.read_bytes())
        with self.assertRaises(ValueError):
            world.report(self.root, last)

    def test_latest_path_must_match_embedded_window(self):
        first = self.capture(TARGET-12*HOUR)
        last = self.capture()
        last.write_bytes(first.read_bytes())
        # Nem usar silenciosamente o original nem depender de ele ainda existir.
        with self.assertRaises(ValueError):
            world.report(self.root, last)
        first.unlink()
        with self.assertRaises(ValueError):
            world.report(self.root, last)

    def test_gfs_predictions_must_be_finite_and_present(self):
        path = self.capture()
        data = world.load(path)
        for index in (9, 10, 11):
            row = data["pairs"][0]
            original = row[index]
            for value in (None, float("nan"), float("inf"), -float("inf")):
                row[index] = value
                # O serializador de produção já recusa NaN e infinitos na gravação.
                path.write_bytes(gzip.compress(json.dumps(data, allow_nan=True).encode()))
                with self.subTest(field=world.HEADER[index], value=value), self.assertRaises(ValueError):
                    world.load(path)
            row[index] = original
