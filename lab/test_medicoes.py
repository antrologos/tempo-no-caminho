from contextlib import redirect_stdout
from datetime import timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import medicoes as m, point_obs
from .test_collect import awc
from .test_point_obs import END, H, NOW
from .test_world import STATIONS


class Medicoes(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "data"

    def metar_batch(self, when, *, recovered=False, failed=False):
        name = "observations-recovered" if recovered else "observations"
        path = self.root / when.strftime(f"%Y/%m/%d/{name}-%H.json")
        rows = [] if failed else [dict(retrieved_at=m.s.iso(when), quality="ok", point_id="A", model="METAR")]
        errors = [{"reason": "HTTP 504"}] if failed else []
        m.collect.save(path, "observations", rows, [], errors, when)
        return path

    def test_metar_midnight_gap_uses_one_larger_compact_request(self):
        now = END + timedelta(hours=7, minutes=48)
        self.metar_batch(END - timedelta(hours=1, minutes=15))
        self.metar_batch(END + timedelta(hours=2), failed=True)
        original = m.collect.collect
        hour = END - timedelta(hours=1)
        report = dict(awc(), obsTime=hour.timestamp())
        requests = []

        def fetch(url):
            requests.append(url)
            return [report], "test", now

        def local(*args, **kwargs):
            return original(*args, **kwargs, clock=lambda: now, fetch=fetch)

        with patch.object(m.s, "now", return_value=now), patch.object(m.collect, "collect", side_effect=local), \
             patch.object(m, "airports", return_value=None), patch.object(m.cemaden, "capture", return_value={}), \
             patch.object(m.inmet_live, "capture", return_value={}), patch.object(m.ghcnh_fill, "capture", return_value={}):
            m.capture(self.root)
            m.capture(self.root)
        self.assertEqual(requests, [m.s.url_for("awc", m.s.points(), 10)])
        path = self.root / now.strftime("%Y/%m/%d/observations-%H.jsonl.gz")
        row, = m.collect.read(path)
        self.assertEqual(row["valid_at"], m.s.iso(hour))
        self.assertEqual(row["retrieved_at"], m.s.iso(now))
        self.assertNotIn("original", row)
        self.assertNotIn("wx_codes", row)

    def test_metar_window_is_bounded_and_includes_recoveries(self):
        self.assertEqual(m.metar_hours(self.root, NOW), 8)
        self.metar_batch(NOW - 18*m.collect.HOUR)
        self.assertEqual(m.metar_hours(self.root, NOW), 12)
        self.metar_batch(NOW - 10*m.collect.HOUR, recovered=True)
        self.assertEqual(m.metar_hours(self.root, NOW), 11)
        self.metar_batch(NOW - 2*m.collect.HOUR)
        self.assertEqual(m.metar_hours(self.root, NOW), 8)

    def test_only_brazilian_whole_hour_readings_once_per_window(self):
        stamp = int(END.timestamp())
        readings = {"SBRJ": [stamp, 24, 0, False], "SBGR": [stamp + 60, 21, 1, None],
                    "LFPG": [stamp, 3, 10, True]}
        with patch.object(m.s, "now", return_value=NOW), patch.object(m.world_metar, "snapshot",
                return_value=(STATIONS, readings, {"generated_at": m.s.iso(NOW)})) as metar:
            m.airports(self.root)
            m.airports(self.root)
        metar.assert_called_once_with()
        stations = point_obs.report(self.root, NOW)["stations"]
        self.assertEqual(len(stations), 1)
        self.assertEqual(stations[0]["station"], "SBRJ")
        self.assertEqual(stations[0]["series"], {"temp": [H, 24], "wind": [H, 0]})

    def test_no_forecast_and_throttling(self):
        with patch.object(m.collect, "collect", return_value={}) as read, \
             patch.object(m, "airports", return_value=None) as airports, \
             patch.object(m.cemaden, "capture", return_value={"errors": [{"reason": "HTTP 429"}]}) as cm, \
             patch.object(m.inmet_live, "capture", return_value={}) as inmet, \
             patch.object(m.ghcnh_fill, "capture", return_value={}) as fill:
            with redirect_stdout(StringIO()):
                m.capture(self.root)
        read.assert_called_once_with(self.root, "observations", 8, compact=True)
        airports.assert_called_once_with(self.root)
        cm.assert_called_once_with(self.root)
        inmet.assert_called_once()
        fill.assert_called_once()

    def test_independent_failure_keeps_other_sources(self):
        with patch.object(m.collect, "collect", side_effect=OSError), \
             patch.object(m, "airports", return_value=None) as airports, \
             patch.object(m.cemaden, "capture", return_value={}) as cm, \
             patch.object(m.inmet_live, "capture", return_value={}), \
             patch.object(m.ghcnh_fill, "capture", return_value={}):
            with redirect_stdout(StringIO()):
                m.capture(self.root)
        airports.assert_called_once_with(self.root)
        self.assertEqual(cm.call_count, 2)
        cm.assert_called_with(self.root, extra=True)
