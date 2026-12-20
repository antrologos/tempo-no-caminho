"""Extrato do Tempo no Ponto com lotes locais e relógio fixo."""
from datetime import datetime, timedelta
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import point_obs as obs, sources as s, world
from .collect import HOUR, encode, save
from .test_world import source

NOW = datetime(2027, 1, 1, 0, 40, tzinfo=s.UTC)
END = NOW.replace(minute=0)
H = int(END.timestamp()) // 3600


class PointObs(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "data"
        self.site = s.stations()[0]
        self.airport = s.points()[0]

    def instrument(self, age, mm, *, source="INMET", **changes):
        point = s.read_panel(s.EXTRA)[0] if source == "CEMADEN" else self.site
        station = point["wmo_id"] if source == "INMET" else point["station_id"]
        t = END-age*HOUR
        row = s.station_record(point, source, station, point["latitude"], point["longitude"],
                               point["altitude_m"], t, END)
        model = {"INMET": "automatic", "CEMADEN": "pluviometro", "NOAA-GHCNh": "GHCNh"}[source]
        row.update(quality="ok", model=model, interval_start=s.iso(t-HOUR), duration_minutes=60,
                   wind_average_minutes=10, values={"precipitation_mm": mm, "temperature_c": 25,
                   "dew_point_c": 19, "relative_humidity_pct": 75, "wind_speed_kmh": 0, "gust_kmh": 20})
        return row | changes

    def stations(self):
        return {p["network"]: p for p in obs.report(self.root, NOW)["stations"]}

    def test_hour_boundaries_measurements_revisions_and_sources(self):
        save(self.root/"inmet-wis2-01.json", "inmet",
             [self.instrument(0, 7), self.instrument(1, 3), self.instrument(2, 0.5),
              self.instrument(3, None, wind_average_minutes=2)],
             [], [], END, panel=s.STATIONS)
        save(self.root/"inmet-wis2-02.json", "inmet",
             [self.instrument(0, 0), self.instrument(1, 2, quality_flags={"status":1})],
             [], [], NOW, panel=s.STATIONS)
        save(self.root/"ghcnh-gauges-00.json", "ghcnh",
             [self.instrument(age, 6, source="NOAA-GHCNh") for age in (0, 1, 3)],
             [], [], NOW, panel=s.STATIONS)
        save(self.root/"cemaden-extra-02.json", "cemaden",
             [self.instrument(0, 1, source="CEMADEN")], [], [], NOW, panel=s.EXTRA)
        data = self.stations()
        self.assertEqual(data["INMET"]["series"], {
            "temp": [H-3, 25, 25, None, 25], "dew": [H-3, 19, 19, None, 19],
            "humid": [H-3, 75, 75, None, 75],
            "wind": [H-2, 0, None, 0], "gust": [H-4, 20, 20, None, 20],
            "rain": [H-3, 0.5, None, 0]})
        self.assertEqual(data["INMET via NOAA/GHCNh"]["series"], {"rain":[H-4, 6]})
        self.assertEqual(data["Cemaden"]["series"], {"rain":[H-1, 1]})

    def test_interval_range_and_future_revision(self):
        rows = [self.instrument(720, 1), self.instrument(2, 2, observed_at=s.iso(END)),
                self.instrument(1, 3, duration_minutes=30),
                self.instrument(0, None, values={"precipitation_mm": False, "temperature_c": -60,
                                                "gust_kmh": 451, "relative_humidity_pct": 101})]
        save(self.root/"inmet-wis2-01.json", "inmet", rows, [], [], END, panel=s.STATIONS)
        save(self.root/"inmet-wis2-02.json", "inmet", [self.instrument(0, 9)],
             [], [], NOW+HOUR, panel=s.STATIONS)
        self.assertEqual(self.stations()["INMET"]["series"], {"temp":[H, -60]})

    def metar(self, t, quality="ok"):
        p = self.airport
        row = s.station_record(p, "NOAA-AWC", p["station_id"], p["latitude"]+.01, p["longitude"],
                               p["altitude_m"]+2, t, END)
        return dict(row, model="METAR", quality=quality, values={"rain":True, "gust_kmh":30,
                    "temperature_c":25, "dew_point_c":12, "wind_speed_kmh":0, "precipitation_mm":7})

    def test_metar_exact_hour_actual_coordinates_and_invalid_correction(self):
        rows = [self.metar(END), self.metar(END-HOUR), self.metar(END-timedelta(minutes=59))]
        save(self.root/"observations-01.json", "observations", rows, [], [], END)
        save(self.root/"observations-02.json", "observations", [self.metar(END-HOUR, "suspect")],
             [], [], NOW)
        site = self.stations()["NOAA/AWC"]
        self.assertEqual(site["lat"], self.airport["latitude"]+.01)
        self.assertEqual(site["series"], {"temp":[H, 25], "dew":[H, 12], "wind":[H, 0]})

    def test_world_brazil_only_and_no_gfs_values(self):
        path = self.root.parent / "world/2027/01/01/00.json.gz"
        path.parent.mkdir(parents=True)
        rows = [[name, country, -22, -43, 30, H*3600+sec, 20, None, False, 21, 5, 900, 8]
                for name, country, sec in (("SBRJ", "BR", 0), ("SBGR", "BR", 60), ("LFPG", "FR", 0))]
        batch = dict(schema=1, fields=world.HEADER, target=s.iso(END), catalogue=3,
                     recent=3, metar={"generated_at":s.iso(NOW)}, gfs=source(END), pairs=rows)
        path.write_bytes(gzip.compress(encode(batch)))
        data = obs.report(self.root, NOW)["stations"]
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["station"], "SBRJ")
        self.assertEqual(data[0]["series"], {"temp":[H, 20]})

    def test_no_overwrite_when_empty_or_too_large(self):
        dest = self.root.parent/"public.json"
        dest.write_bytes(b"anterior")
        with patch("sys.argv", ["point_obs", "--data", str(self.root), "--output", str(dest)]), \
                patch.object(s, "now", return_value=NOW):
            with self.assertRaises(ValueError):
                obs.main()
            save(self.root/"observations-00.json", "observations", [self.metar(END)], [], [], END)
            with patch.object(obs, "MAX_BYTES", 20), self.assertRaises(ValueError):
                obs.main()
        self.assertEqual(dest.read_bytes(), b"anterior")
