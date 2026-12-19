"""Ensaios sem rede para GOES-19. Exemplos NetCDF construídos em memória."""
from datetime import datetime, timedelta
from importlib.util import find_spec
from http.client import IncompleteRead
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
from unittest import TestCase, skipUnless
from unittest.mock import patch
from urllib.error import HTTPError

from . import lightning as glm
from . import sources as s

END = datetime(2027, 1, 1, 0, 5, tzinfo=s.UTC)
NOW = END + glm.DELAY + timedelta(seconds=5)
BEFORE = END - glm.STEP
ALL = [END-i*glm.STEP for i in range(1, glm.SLOTS+1)]


def key(start, lag=3):
    def label(dt):
        return dt.strftime("%Y%j%H%M%S0")
    stop = start + glm.STEP
    return (glm._prefix(start) + f"OR_GLM-L2-LCFA_G19_s{label(start)}_e{label(stop)}"
            f"_c{label(stop+timedelta(seconds=lag))}.nc")


def xml(prefix, entries):
    content = "".join(f"<Contents><Key>{k}</Key></Contents>" for k in entries)
    return (f'<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
            f'<Name>noaa-goes19</Name><Prefix>{prefix}</Prefix><IsTruncated>false</IsTruncated>'
            f'{content}</ListBucketResult>').encode()


def bucket(url):
    if "?list-type=2&prefix=" in url:
        prefix = url.split("prefix=")[1]
        return xml(prefix, [key(dt) for dt in ALL if glm._prefix(dt) == prefix])
    return b"file"


def mock_parse(payload, filename, start, begin):
    return ([[int(start.timestamp()), -12.111, -54.222]], 0, False)


class SnapshotTests(TestCase):
    def test_americas_geography(self):
        for lat,lon in [(43.65,-79.38), (19.43,-99.13), (4.71,-74.07), (-34.6,-58.38),
                        (-33.45,-70.67), (-23.55,-46.63), (18.5,-69.9), (-3.85,-32.43)]:
            self.assertTrue(glm.in_bounds(lat,lon))
        for lat,lon in [(49,-123), (51,-75), (-51,-74), (49,-27), (0,0), (0,179), (0,-19), (21.303,-28.682)]:
            self.assertFalse(glm.in_bounds(lat,lon))

    def test_one_revision_per_interval_no_future(self):
        prefix = glm._prefix(BEFORE)
        keys = [key(BEFORE), key(BEFORE, lag=6), key(BEFORE, lag=400),
                key(BEFORE-glm.STEP).replace("G19", "G16"), key(END), prefix+"bad",
                "https://example.invalid/x", key(BEFORE+timedelta(seconds=1))]
        selected = glm.catalog(xml(prefix, keys), prefix, ALL, NOW)
        self.assertEqual(selected, {BEFORE:key(BEFORE, lag=6)})

    def test_corrupt_or_truncated_list(self):
        prefix = glm._prefix(BEFORE)
        valid = xml(prefix, [key(BEFORE)])
        for bad in [valid.replace(b"false", b"true"), valid.replace(b"goes19", b"goes18"),
                    valid.replace(prefix.encode(), b"../"), b"<!DOCTYPE test>"]:
            with self.assertRaises(ValueError):
                glm.catalog(bad, prefix, ALL, NOW)

    def test_year_rollover_and_clock_utc(self):
        counters = []
        def fetch(url):
            counters.append(url)
            return bucket(url)
        with patch.object(glm, "parse", mock_parse):
            data = glm.capture(fetch=fetch, clock=lambda: NOW)
        self.assertEqual(len(counters), 32)
        self.assertEqual(data["window_end"], s.iso(END))
        self.assertEqual(data["domain"], "goes19-americas-v1")
        self.assertEqual(data["bounds"],[-130.2,-50,-31,50])
        self.assertEqual(data["window_start"], "2026-12-31T23:55:00Z")
        self.assertEqual(data["received"], 30)
        self.assertEqual(data["coverage"], "complete")
        self.assertEqual(data["latest_at"], s.iso(END))
        self.assertEqual(len(data["flashes"]), 30)
        self.assertEqual(data["flashes"], sorted(data["flashes"], reverse=True))
        with self.assertRaises(ValueError):
            glm.capture(fetch=bucket, clock=lambda: NOW.replace(tzinfo=None))

    def test_no_recent_data_ages_actual_file(self):
        def fetch(url):
            if url.endswith(key(BEFORE)):
                raise HTTPError(url, 404, "missing", {}, None)
            return bucket(url)
        with patch.object(glm, "parse", mock_parse):
            data = glm.capture(fetch=fetch, clock=lambda: NOW)
        self.assertEqual(data["latest_at"], s.iso(BEFORE))
        self.assertEqual(data["coverage"], "partial")
        self.assertEqual(data["received"],29)
        self.assertEqual(len(data["flashes"]),29)

    def test_degraded_navigation_and_truncation(self):
        def degraded(*args):
            flashes, n, _ = mock_parse(*args)
            return flashes, n, True
        with patch.object(glm, "parse", degraded), patch.object(glm,"MAX_FLASHES",2):
            data = glm.capture(fetch=bucket,clock=lambda: NOW)
        self.assertEqual(data["errors"]["truncated"],28)
        self.assertEqual(data["coverage"], "partial")
        self.assertEqual(data["degraded"],30)
        self.assertEqual(data["flashes"][0][0],int(BEFORE.timestamp()))

    def test_explicit_unavailable_no_retry_after_quota(self):
        calls = []
        def limited(url):
            calls.append(url)
            raise HTTPError(url,429,"quota",{},None)
        data = glm.capture(fetch=limited,clock=lambda: NOW)
        self.assertEqual(len(calls),1)
        self.assertEqual(data["coverage"],"unavailable")
        self.assertIsNone(data["latest_at"])
        self.assertEqual(data["flashes"],[])
        with TemporaryDirectory() as directory:
            target = Path(directory, "snapshot.json")
            with patch.object(glm, "capture", return_value=data), patch.object(
                    sys, "argv",["lightning","--output",str(target)]), patch("builtins.print"):
                with self.assertRaises(SystemExit):
                    glm.main()
            self.assertEqual(json.loads(target.read_bytes()),data)

    def test_deadline_and_one_retry(self):
        def network_failure(url):
            raise HTTPError(url,503,"unavailable",{},None)
        with patch.object(glm,"sleep") as pause, self.assertRaises(HTTPError):
            glm._request("test",network_failure,float("inf"),Event())
        pause.assert_called_once()
        with self.assertRaises(TimeoutError):
            glm._request("test",network_failure,0,Event())

    def test_transport_truncated_does_not_destroy_other_frames(self):
        def truncated(url):
            if url.endswith(key(BEFORE)):
                raise IncompleteRead(b"partial")
            return bucket(url)
        with patch.object(glm,"parse",mock_parse), patch.object(glm,"sleep"):
            data = glm.capture(fetch=truncated,clock=lambda:NOW)
        self.assertEqual(data["coverage"],"partial")
        self.assertEqual(data["received"],29)
        self.assertEqual(data["errors"]["IncompleteRead"],1)

    def test_empty_region_and_missing_frames_are_distinct(self):
        with patch.object(glm,"parse",return_value=([],0,False)):
            received = glm.capture(fetch=bucket,clock=lambda:NOW)
        missing = glm.capture(fetch=lambda _:b"",clock=lambda:NOW)
        self.assertEqual(received["flashes"],missing["flashes"])
        self.assertEqual(received["coverage"],"complete")
        self.assertEqual(missing["coverage"],"unavailable")


def example(change=None):
    import h5py
    import numpy as np
    stream = io.BytesIO()
    with h5py.File(stream, "w") as f:
        f.attrs.update(platform_ID=b"G19", production_data_source=b"Realtime",
                       dataset_name=key(BEFORE).split("/")[-1], time_coverage_start=s.iso(BEFORE),
                       time_coverage_end=s.iso(END))
        f["percent_navigated_L1b_events"] = 1.
        f["percent_uncorrectable_L0_errors"] = 0.
        f["lon_field_of_view_bounds"] = [-139.4,-11.]
        f["lat_field_of_view_bounds"] = [57.6,-57.6]
        f["nominal_satellite_subpoint_lon"] = -75.2
        f["nominal_satellite_subpoint_lat"] = 0.
        f["flash_count"] = 7
        f["flash_id"] = np.arange(7, dtype="int16")
        f["flash_quality_flag"] = np.array([0,1,-1,0,0,0,0], dtype="int16")
        f["flash_quality_flag"].attrs.update(units=b"1", _FillValue=-1,
            flag_meanings=b"good_quality_qf degraded", flag_values=[0,1])
        f["flash_lat"] = np.array([-23.5,-23,-23,-23,float("nan"),-23,-23])
        f["flash_lat"].attrs["units"] = b"degrees_north"
        f["flash_lon"] = np.array([-42.25,-42,-42,-19,-42,-45.78,-45.6])
        f["flash_lon"].attrs["units"] = b"degrees_east"
        f[glm.TIME_KEY] = np.array([50000,10000,10000,10000,10000,9800,64000],dtype="uint16").view("int16")
        f[glm.TIME_KEY].attrs.update(_Unsigned=b"true",scale_factor=.0004,add_offset=-4,
                                      units=BEFORE.strftime("seconds since %Y-%m-%d %H:%M:%S.000"))
        if change:
            change(f)
    return stream.getvalue()


@skipUnless(find_spec("h5py"),"instale h5py para testar os arquivos GLM")
class FileTests(TestCase):
    def decode(self, change=None, begin=None):
        return glm.parse(example(change),key(BEFORE),BEFORE,begin or ALL[-1])

    def test_unsigned_time_quality_position_and_previous_group(self):
        flashes,rejected,degraded = self.decode()
        self.assertEqual(flashes,[[int(BEFORE.timestamp())+16,-23.5,-42.25],
                                  [int(BEFORE.timestamp())-1,-23,-45.78]])
        self.assertEqual(rejected,4)  # uma coordenada válida fora do recorte não é rejeição
        self.assertFalse(degraded)
        self.assertEqual(len(self.decode(begin=BEFORE)[0]),1)

    def test_partial_and_invalid_navigation(self):
        self.assertTrue(self.decode(lambda f:f["percent_uncorrectable_L0_errors"].__setitem__((),.05))[2])
        with self.assertRaises(ValueError):
            self.decode(lambda f:f["percent_navigated_L1b_events"].__setitem__((),-999))

    def test_position_outside_brazil_and_satellite_relocation(self):
        def move(f):
            f["flash_lat"][0], f["flash_lon"][0] = 19.432, -99.133
        self.assertEqual(self.decode(move)[0][0][1:],[19.432,-99.133])
        with self.assertRaises(ValueError):
            self.decode(lambda f:f["nominal_satellite_subpoint_lon"].__setitem__((),-136.8))
        with self.assertRaises(ValueError):
            self.decode(lambda f:f["lat_field_of_view_bounds"].__setitem__(0,40.))

    def test_mismatch_time_satellite_instrument_and_position(self):
        for k,v in [("platform_ID","G16"),("production_data_source","Test"),
                    ("dataset_name","other.nc"),("time_coverage_start",s.iso(END))]:
            with self.subTest(key=k), self.assertRaises(ValueError):
                self.decode(lambda f:f.attrs.__setitem__(k,v))
        for k in ["flash_lat","flash_lon",glm.TIME_KEY]:
            with self.subTest(key=k), self.assertRaises(ValueError):
                self.decode(lambda f:f[k].attrs.__setitem__("units","unexpected"))
        with self.assertRaises(ValueError):
            self.decode(lambda f:f["flash_id"].__setitem__(5,0))
        with self.assertRaises(ValueError):
            self.decode(lambda f:f["flash_count"].__setitem__((),50_001))
        with self.assertRaises(ValueError):
            glm.parse(b"not HDF5",key(BEFORE),BEFORE,ALL[-1])
