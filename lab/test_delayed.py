"""Retransmissões tardias de chuva. Ensaios locais sem rede."""
from datetime import timedelta
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from . import collect, ghcnh_fill as fill, operational as op, sources as s
from .test_ghcnh_fill import END, H, NOW, SITE, parquet, row, wis2

DAY = timedelta(days=1)


class DelayedTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        self.site = next(p for p in s.stations() if p["point_id"] == "IN81609")

    @skipUnless(find_spec("duckdb"), "requer DuckDB para Parquet")
    def test_daily_recheck_of_old_reports_without_more_requests_or_duplicates(self):
        def capture(at, rows):
            data = parquet(rows)
            return fill.capture(self.data, [SITE], clock=lambda: at,
                                fetch=lambda _: (data, s.digest(data), at))

        # Sábado. No domingo o arquivo já contém a hora antiga, fora dos 7 dias.
        capture(NOW, [row(0, None)])
        sunday = capture(NOW + DAY, [row(10*24)])
        self.assertEqual(len(sunday["requests"]), 1)
        self.assertEqual(sunday["records"], 1)
        self.assertEqual(sunday["requests"][0]["window_first_end"], s.iso(END+DAY-719*H))
        tuesday = capture(NOW + 3*DAY, [row(10*24), row(28*24)])
        self.assertEqual(len(tuesday["requests"]), 1)
        self.assertEqual(tuesday["records"], 0)  # 13 dias já recuperado, o de 31 fica fora.
        self.assertEqual(tuesday["requests"][0]["availability"]["unchanged_archive"], 1)
        wednesday = capture(NOW + 4*DAY, [row(10*24, 0)])
        self.assertEqual(wednesday["records"], 1)  # correção explícita para zero
        self.assertEqual(capture(NOW + 5*DAY, [row(10*24, 0)])["records"], 0)
        self.assertEqual(capture(NOW + 6*DAY, [row(10*24)])["records"], 1)
        self.assertEqual(fill._window(self.data, NOW + 7*DAY)[0], END + 7*DAY - 167*H)

    def test_latest_wis2_revision_controls_block(self):
        folder = self.data / "2026/12/19"
        collect.save(folder/"inmet-wis2-04.json", "inmet",
                     [wis2(0, 0), wis2(1, None), wis2(2, None, True)], [], [], NOW, panel=s.STATIONS)
        collect.save(folder/"inmet-wis2-05.json", "inmet",
                     [wis2(0, None), wis2(1, None, True), wis2(2, 0)], [], [], NOW+H, panel=s.STATIONS)
        blocked = fill._wis2(self.data, END-4*H, NOW+H)
        self.assertEqual(blocked, {(SITE["wmo_id"], s.iso(END-H)): "wis2_quality_rejected",
                                   (SITE["wmo_id"], s.iso(END-2*H)): "already_in_wis2"})

    def save(self, name, rows, at):
        collect.save(self.data/(name+".json"), name.split("-")[0], rows, [], [], at, panel=s.STATIONS)

    def observed(self, i, mm, at, direct=False, **changes):
        end = END+i*H
        site = self.site
        source, station, model = ("INMET", site["wmo_id"], "automatic") if direct else (
                                  "NOAA-GHCNh", site["archive_id"], "GHCNh")
        base = s.station_record(site, source, station, site["latitude"], site["longitude"],
                                site["altitude_m"], end, at)
        return dict(base, model=model, interval_start=s.iso(end-H), duration_minutes=60,
                    quality="ok" if mm is not None else "partial",
                    values={"precipitation_mm": mm}) | changes

    def score(self, at):
        return op.evaluate(self.data, self.root/"benchmarks", clock=lambda: at)

    def test_late_pairs_only_fill_gaps_and_keep_original_forecast(self):
        decision = END-3*H
        rows = []
        for i in range(4):
            base = dict(source="open-meteo", point_id=self.site["point_id"], kind="forecast",
                        quality="ok", retrieved_at=s.iso(decision), duration_minutes=60,
                        valid_at=s.iso(END+i*H), interval_start=s.iso(END+(i-1)*H))
            rows.extend(dict(base, model=k, values={"precipitation_mm": 1}) for k in op.MODELS)
            rows.extend(dict(base, model=k, values={"members_mm": [1]*op.MEMBERS[k[9:]][1]})
                        for k in op.ENSEMBLES)
        self.save("forecasts-01", rows, decision)
        self.score(decision+H/12)
        day, late = NOW+DAY, NOW+10*DAY
        self.save("inmet-wis2-04", [self.observed(0, 0, day, True), self.observed(1, None, day, True),
                                    self.observed(2, None, day, True, quality_flags={"bad": 1})], day)
        self.save("ghcnh-gauges-00", [self.observed(i, 1, late) for i in range(4)], late)
        self.save("ghcnh-gauges-01", [self.observed(1, 0, late+DAY)], late+DAY)
        with patch.object(op, "run_js", side_effect=AssertionError):
            before, = self.score(late)["groups"]
            self.assertEqual((before["measured"], before["from_ghcnh"]), (1, 0))
            report = self.score(late+H)
            after, = report["groups"]
            self.assertEqual((after["phase"], after["source"]), ("prospective", "INMET"))
            self.assertEqual((after["paired_rain"], after["from_ghcnh"]), (3, 2))
            self.assertEqual(after["paired"]["rain"]["equal"]["hits"], 2)
            self.assertEqual(report["counts"]["observed_site_hours"], 3)
            self.assertIn("Avaliamos **2 previsões**", op.markdown(report))
            revised, = self.score(late+DAY+H)["groups"]
            self.assertEqual(revised["measured"], 3)
            self.assertEqual(revised["paired"]["rain"]["equal"]["hits"], 1)

    def test_wrong_interval_or_position_excluded_and_wrong_station_refused(self):
        late = NOW+10*DAY
        self.save("ghcnh-gauges-00", [self.observed(0, 0, late, interval_start=s.iso(END)),
                                      self.observed(1, 0, late, distance_km=6)], late)
        self.assertEqual(self.score(late+H)["counts"]["observed_site_hours"], 0)
        self.save("ghcnh-gauges-01", [self.observed(2, 2, late, station_id="BRM00099999")], late)
        with self.assertRaisesRegex(ValueError, "estação divergente"):
            self.score(late+H)
