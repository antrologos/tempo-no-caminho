"""Ensaios offline de Parquet, deduplicação WIS2 e recuperação de lacunas."""
from datetime import datetime, timedelta
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from urllib.error import HTTPError

from . import ghcnh_fill as fill
from . import sources as s
from .collect import read, save

END = datetime(2026, 12, 19, 4, tzinfo=s.UTC)
NOW = END + timedelta(minutes=40)
SITE = dict(wmo_id="81682", archive_id="BRM00081682", inmet_id="A202", station_id="BRM00081682",
            point_id="IN81682", latitude=-1.30083, longitude=-47.94806, altitude_m=47.1)
H = fill.HOUR


def row(offset=0, mm=1.8, **updates):
    fields = dict(zip(fill.COLUMNS, (SITE["archive_id"], s.iso(END-offset*H)[:-1], -1.3, -47.95, 66.5,
                                     mm, None, None, "FM94_1", "412", "WMO-81682")))
    return tuple((fields | updates)[k] for k in fill.COLUMNS)


def parquet(rows):
    import duckdb

    with TemporaryDirectory() as tmp, duckdb.connect() as db:
        path = Path(tmp) / "sample.parquet"
        numeric = {"LATITUDE", "LONGITUDE", "ELEVATION", "precipitation"}
        fields = [k + (" DOUBLE" if k in numeric else " VARCHAR") for k in fill.COLUMNS]
        db.execute("CREATE TABLE observations(" + ", ".join(fields) + ")")
        db.executemany("INSERT INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
        db.table("observations").write_parquet(str(path))
        return path.read_bytes()


def wis2(offset, value, flagged=False):
    t = END - offset * H
    row = s.station_record(SITE, "INMET", "A202", -1.30083, -47.94806, 47.1, t, NOW)
    return {**row, "model": "automatic", "duration_minutes": 60, "interval_start": s.iso(t-H),
            "quality_flags": {"qualityInformationAwsData": int(flagged)},
            "quality": "partial" if value is not None else "missing", "values": {"precipitation_mm": value}}


class TestArchiveSelection(TestCase):
    def test_explicit_id_and_alias(self):
        self.assertEqual(fill._stations([SITE, dict(SITE, archive_id="")]), {SITE["archive_id"]: SITE})
        for bad in [dict(SITE, wmo_id="99999"), dict(SITE, archive_id="BRM00081682x"),
                    dict(SITE, station_id="BRM00081683"), dict(SITE, altitude_m=float("nan"))]:
            with self.assertRaises(ValueError):
                fill._stations([bad])
        with self.assertRaises(ValueError):
            fill._stations([SITE, SITE])


@skipUnless(find_spec("duckdb"), "instale duckdb==1.4.4 para os testes Parquet")
class TestFill(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_capture(self, rows, clock=NOW):
        data = parquet(rows)
        return fill.capture(self.root, [SITE], clock=lambda: clock, fetch=lambda url: (data, s.digest(data), clock))

    def test_valid_hourly_and_spatial_checks(self):
        info = self.run_capture([row(0, 0.0), row(719, 0.2), row(720), row(-1), row(1, None),
                                 row(2, LATITUDE=-2), row(3, ELEVATION=148),
                                 row(4, precipitation_Quality_Code="Q"),
                                 row(5, precipitation_Measurement_Code="T"),
                                 row(6, precipitation_Source_Station_ID="WMO-99999")])
        self.assertEqual(info["data_type"], "ghcnh")
        self.assertEqual(info["panel_sha256"], s.digest(s.STATIONS.read_bytes()))
        self.assertEqual(info["errors"], [])
        stats = info["requests"][0]["availability"]
        self.assertEqual(stats, {"reported_hours": 8, "positive": 1, "explicit_zero": 1,
                                 "missing_precipitation": 1, "unmatched_location": 2,
                                 "quality_flag": 1, "trace": 1, "other_origin": 1})
        rows = list(read(next(self.root.rglob("ghcnh-gauges-00.jsonl.gz"))))
        self.assertEqual([r["values"] for r in rows], [{"precipitation_mm": 0.2}, {"precipitation_mm": 0.0}])
        self.assertTrue(all(r["source"] == "NOAA-GHCNh" and r["station_id"] == SITE["archive_id"]
                            and r["point_id"] == SITE["point_id"] and r["wmo_id"] == SITE["wmo_id"]
                            and r["inmet_id"] == SITE["inmet_id"] for r in rows))

    def test_wis2_precedes_archive_and_no_override_of_bad_quality(self):
        save(self.root / "2026/12/19/inmet-wis2-04.json", "inmet",
             [wis2(0, 0), wis2(1, 2.5), wis2(2, None, True), wis2(3, None)], [], [], NOW, panel=s.STATIONS)
        info = self.run_capture([row(i) for i in range(4)])
        self.assertEqual(info["records"], 1)
        stats = info["requests"][0]["availability"]
        self.assertEqual(stats["already_in_wis2"], 2)
        self.assertEqual(stats["wis2_quality_rejected"], 1)
        result = next(read(next(self.root.rglob("ghcnh-gauges-00.jsonl.gz"))))
        self.assertEqual(result["valid_at"], s.iso(END - 3*H))

    def test_complete_wis2_is_success_and_idempotent(self):
        save(self.root / "2026/12/19/inmet-wis2-04.json", "inmet", [wis2(0, 0)], [], [], NOW, panel=s.STATIONS)
        info = self.run_capture([row()])
        self.assertEqual(info["records"], 0)
        self.assertEqual(info["errors"], [])
        self.assertEqual(info, fill.capture(self.root, [SITE], fetch=lambda _: self.fail(), clock=lambda: NOW))
        self.assertEqual(fill._window(self.root, NOW + 24*H), (END - 143*H, END + 24*H))
        self.assertEqual(fill._window(self.root, NOW + 8*24*H)[0], END + (8*24-719)*H)

    def test_year_change(self):
        new = datetime(2027, 1, 1, 0, 5, tzinfo=s.UTC)
        info = self.run_capture([row(), row(DATE="2027-01-01T00:00:00")], new)
        self.assertEqual([req["year"] for req in info["requests"]], [2026, 2027])
        self.assertEqual(info["records"], 2)

    def test_no_extra_yearly_downloads_in_january(self):
        monday = datetime(2027, 1, 11, 1, tzinfo=s.UTC)
        info = self.run_capture([row()], monday)
        self.assertEqual([r["year"] for r in info["requests"]], [2026, 2027])
        tuesday = self.run_capture([row(DATE="2027-01-01T00:00:00")], monday+24*H)
        self.assertEqual([r["year"] for r in tuesday["requests"]], [2027])
        self.assertEqual(tuesday["records"], 1)

    def test_global_failure_stops_after_one_group(self):
        for status in (429, 503):
            def refuse(url):
                raise HTTPError(url, status, "unavailable", {}, None)
            sites = [p for p in s.stations() if p.get("archive_id")]
            info = fill.capture(self.root / str(status), sites, fetch=refuse, clock=lambda: NOW)
            self.assertEqual(len(info["errors"]), fill.WORKERS)

    def test_partial_failure_is_registered(self):
        def throttled(url):
            raise HTTPError(url, 429, "throttled", {}, None)
        info = fill.capture(self.root, [SITE], fetch=throttled, clock=lambda: NOW)
        self.assertEqual(info["errors"][0]["reason"], "HTTP 429")
        self.assertEqual(info["records"], 0)
        self.assertEqual(fill._window(self.root, NOW + 24*H)[0], END + (24-719)*H)

    def test_duplicate_hour_fails_closed(self):
        info = self.run_capture([row(), row()])
        self.assertEqual(info["errors"][0]["reason"], "ValueError")
        self.assertEqual(info["records"], 0)
