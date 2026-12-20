from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import medicoes as m, point_obs
from .test_point_obs import END, H, NOW
from .test_world import STATIONS


class Medicoes(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "data"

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
