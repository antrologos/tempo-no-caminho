"""Regressões offline do leitor GFS, incluindo mensagens GRIB2 feitas pelo ecCodes."""
from datetime import datetime, timedelta, timezone
from importlib.util import find_spec
import unittest
from unittest.mock import MagicMock, patch

from . import world_gfs as g

CYCLE = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
VALID = CYCLE + timedelta(hours=12)
INDEX = b"""1:0:d=2026121912:TMP:2 m above ground:12 hour fcst:
2:100:d=2026121912:UGRD:10 m above ground:12 hour fcst:
3:210:d=2026121912:VGRD:10 m above ground:12 hour fcst:
4:310:d=2026121912:VIS:surface:12 hour fcst:
5:425:d=2026121912:OTHER:surface:12 hour fcst:
"""


def _sample(short, **changes):
    import eccodes as ec
    msg = ec.codes_grib_new_from_samples("regular_ll_sfc_grib2")
    try:
        config = dict(centre="kwbc", dataDate=20261219, dataTime=1200, step=12, shortName=short,
                      typeOfProcessedData="fc", Ni=1440, Nj=721, numberOfDataPoints=1038240,
                      numberOfValues=1038240, iDirectionIncrementInDegrees=.25,
                      jDirectionIncrementInDegrees=.25, latitudeOfFirstGridPointInDegrees=90,
                      longitudeOfFirstGridPointInDegrees=0, latitudeOfLastGridPointInDegrees=-90,
                      longitudeOfLastGridPointInDegrees=359.75)
        config.update(changes)
        for k, v in config.items():
            ec.codes_set(msg, k, v)
        return ec.codes_get_message(msg)
    finally:
        ec.codes_release(msg)


class TestGfs(unittest.TestCase):
    def test_time(self):
        for lead in (6, 11, 24):
            self.assertEqual(g._lead(CYCLE, CYCLE + timedelta(hours=lead)), lead)
        for c, v in [(CYCLE, CYCLE + timedelta(hours=5)), (CYCLE, CYCLE + timedelta(hours=25)),
                     (CYCLE.replace(hour=7), VALID), (CYCLE, VALID.replace(minute=1)),
                     (CYCLE, VALID.replace(tzinfo=None))]:
            with self.assertRaises(ValueError):
                g._lead(c, v)

    def test_nearest(self):
        self.assertEqual(g._nearest(0, -180), g._nearest(0, 180))
        self.assertEqual(g._nearest(0, -179.99), (360 * 1440 + 720, 1.112))
        self.assertEqual(g._nearest(90, -.01)[0], 0)
        self.assertEqual(g._nearest(-90, -.25)[0], 1038239)
        self.assertLess(g._nearest(.125, .125)[1], 19.7)
        for pair in [(91, 0), (0, 181), (float("nan"), 0)]:
            with self.assertRaises(ValueError):
                g._nearest(*pair)

    def test_index(self):
        ranges = g._ranges(INDEX, CYCLE, 12)
        self.assertEqual(ranges["VIS", "surface"], (310, 424))
        for bad in (INDEX.split(b"5:425")[0] + b"5", INDEX.replace(b"310", b"210"), INDEX.replace(b"12 hour", b"6 hour"),
                    INDEX.replace(b"VIS", b"TMP"), INDEX.replace(b"1912:", b"1906:"),
                    INDEX.replace(b"12 hour fcst", b"6-12 hour ave fcst")):
            with self.assertRaises(ValueError):
                g._ranges(bad, CYCLE, 12)

    @patch.object(g, "urlopen")
    def test_range_integrity(self, open_url):
        response = MagicMock(status=206, headers={"ETag": "a", "Content-Range": "bytes 2-4/10",
                                                  "Last-Modified": "Sat, 19 Dec 2026 12:00:00 GMT"})
        open_url.return_value.__enter__.return_value = response
        response.read.return_value = b"abc"
        self.assertEqual(g._fetch("https://example.org", 2, 4), (b"abc", ("a", 10, CYCLE)))
        for stamp in ("", "Sat, 19 Dec 2026 12:00:00 -0300", "invalid"):
            response.headers["Last-Modified"] = stamp
            with self.assertRaises((OSError, ValueError)):
                g._fetch("https://example.org", 2, 4)
        response.headers["Last-Modified"] = "Sat, 19 Dec 2026 12:00:00 GMT"
        for status, body, end in [(200, b"abc", 4), (206, b"ab", 4), (206, b"abc", 3)]:
            response.status, response.read.return_value = status, body
            with self.assertRaises(OSError):
                g._fetch("https://example.org", 2, end)

    @patch.object(g.s, "download", return_value=(INDEX, "sha", VALID))
    @patch.object(g, "_fetch", return_value=(b"msg", ("etag", 500, CYCLE)))
    @patch.object(g, "_decode", side_effect=[[293.15], [-3], [4], [800]])
    def test_snapshot(self, decode, fetch, download):
        values, origin = g.snapshot(CYCLE, VALID, {"ABCD": (0, -180, 1, "XX")})
        self.assertEqual(values["ABCD"], [20, 18, 800, 0])
        self.assertEqual(origin["fields"]["VIS"]["sha256"], g.s.digest(b"msg"))
        self.assertTrue(origin["url"].endswith("/gfs.20261219/12/atmos/gfs.t12z.pgrb2.0p25.f012"))
        self.assertEqual(fetch.call_count, 4)
        self.assertEqual(origin["last_modified"], g.s.iso(CYCLE))
        fetch.side_effect = [(b"msg", ("etag", 500, stamp)) for stamp in (CYCLE, VALID)]
        decode.side_effect = [[293.15]]
        with self.assertRaisesRegex(OSError, "alterado"):
            g.snapshot(CYCLE, VALID, {"ABCD": (0, -180, 1, "XX")})

    @unittest.skipUnless(find_spec("eccodes"), "ecCodes ausente")
    def test_grib_metadata(self):
        for spec in g.FIELDS.values():
            data = _sample(spec[0])
            self.assertEqual(len(g._decode(data, spec, CYCLE, VALID, 12, [0, 1038239])), 2)
        spec = g.FIELDS["VIS", "surface"]
        data = _sample("vis")
        for invalid in (data[:-1], _sample("vis", step=6), _sample("vis", dataDate=20261218),
                        _sample("vis", scanningMode=128), _sample("10v")):
            with self.assertRaises(ValueError):
                g._decode(invalid, spec, CYCLE, VALID, 12, [0])
        with self.assertRaisesRegex(ValueError, "units"):
            g._decode(data, ("vis", "surface", 0, "km"), CYCLE, VALID, 12, [0])
