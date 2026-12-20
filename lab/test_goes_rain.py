"""Ensaios offline. Catálogos e NetCDF sintéticos, sem downloads."""
from datetime import datetime, timedelta
from http.client import IncompleteRead
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from . import goes_rain as g
from .sources import UTC

NOW = datetime(2027, 1, 1, 0, 4, tzinfo=UTC)
END = NOW - timedelta(minutes=4, seconds=8)
ENDS = [END - timedelta(minutes=10*i) for i in range(3, -1, -1)]


def key(end, lag=5):
    start = end - timedelta(seconds=570)
    created = end + timedelta(seconds=lag)
    return (g._prefix(start) + f"OR_ABI-L2-RRQPEF-M6_G19_s{start:%Y%j%H%M%S}0"
            f"_e{end:%Y%j%H%M%S}0_c{created:%Y%j%H%M%S}0.nc")


def new_key(end):
    start = end - timedelta(seconds=570)
    created = end + timedelta(seconds=60)
    return (g._enterprise_prefix(start) + f"RRQPEF_v1r1_g19_s{start:%Y%m%d%H%M%S}6"
            f"_e{end:%Y%m%d%H%M%S}5_c{created:%Y%m%d%H%M%S}8.nc")


def catalog(prefix, keys, size=4, published=NOW):
    rows = "".join(f"<Contents><Key>{k}</Key><Size>{size}</Size>"
                   f"<LastModified>{published.isoformat()}</LastModified></Contents>"
                   for k in keys if k.startswith(prefix))
    return (f'<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
            f'<Name>noaa-goes19</Name><Prefix>{prefix}</Prefix><IsTruncated>false</IsTruncated>'
            f'{rows}</ListBucketResult>').encode()


class ServiceTests(TestCase):
    def test_enterprise_is_current_and_uses_original_deadline(self):
        calls = []

        def fetch(url, limit):
            self.assertTrue(url.startswith(g.ENTERPRISE_BASE))
            calls.append(url)
            if "?" not in url:
                return b'file'
            prefix = url.split('prefix=')[1]
            xml = catalog(prefix, map(new_key, ENDS))
            with self.assertRaises(ValueError):
                list(g._catalog(xml, prefix, NOW))
            return xml.replace(b"noaa-goes19", g.BUCKET.encode())

        with patch.object(g, "_decode", side_effect=lambda raw, scan, sites: scan[1]):
            self.assertEqual(g.frames(NOW, {}, fetch=fetch), [t+timedelta(seconds=.5) for t in ENDS[1:]])
        self.assertEqual(len(calls), 5)
        self.assertEqual(calls[-1], g.ENTERPRISE_BASE+new_key(END))
        prefix = g._enterprise_prefix(END)
        future = catalog(prefix, map(new_key, ENDS), published=NOW+timedelta(seconds=1))
        self.assertFalse(list(g._catalog(future.replace(b"noaa-goes19", g.BUCKET.encode()), prefix, NOW)))
        with self.assertRaisesRegex(g.Unavailable, "incompatíveis"):
            g._select([(new_key(ENDS[0]), 4), (key(ENDS[1]), 4), (new_key(ENDS[2]), 4)], NOW)

    def test_budget_rollover_and_revisions(self):
        requests = []
        keys = [key(t) for t in ENDS] + [key(END, 7), key(END, 400)]

        def fetch(url, limit):
            requests.append((url, limit))
            return catalog(url.split("prefix=")[1], keys) if "?" in url else b"file"

        with patch.object(g, "_decode", side_effect=lambda raw, scan, sites: scan[1]):
            self.assertEqual(g.frames(NOW, {}, fetch=fetch, enterprise=False), ENDS[1:])
        self.assertEqual(len(requests), 5)
        self.assertEqual(sum(size for _, size in requests), 2 * 65536 + 3 * 5 * 1024**2)
        self.assertEqual(requests[-1][0], g.BASE + key(END, 7))

    def test_future_publication_bad_catalog_and_size_no_download(self):
        for size, published, broken in ((g.MAX_FILE+1, NOW, False), (4, NOW+timedelta(seconds=1), False),
                                         (4, NOW, True)):
            def fetch(url, limit):
                self.assertIn("prefix=", url)
                result = catalog(url.split("prefix=")[1], map(key, ENDS), size, published)
                return result.replace(b"false", b"true") if broken else result
            with self.assertRaises(g.Unavailable):
                g.frames(NOW, {}, fetch=fetch, enterprise=False)

    def test_replay_catalog_respects_publication(self):
        keys = [key(t) for t in ENDS]
        prefix = g._prefix(END)
        with TemporaryDirectory() as root, patch.object(g, "_decode", side_effect=lambda raw, scan, sites: scan[1]):
            for k in keys:
                (Path(root) / Path(k).name).write_bytes(b"file")
            self.assertEqual(g.replay(root, NOW, {}), ENDS[1:])
            target = Path(root) / "catalog.xml"
            target.write_bytes(catalog(prefix, keys))
            self.assertEqual(g.replay(root, NOW, {}), ENDS[1:])
            target.write_bytes(catalog(prefix, keys, published=NOW + timedelta(seconds=1)))
            with self.assertRaisesRegex(g.Unavailable, "nenhum quadro"):
                g.replay(root, NOW, {})

    def test_unavailable(self):
        with self.assertRaises(g.Unavailable):
            g.frames(NOW, {}, fetch=lambda *_: (_ for _ in ()).throw(IncompleteRead(b"")))
        with self.assertRaisesRegex(g.Unavailable, "20 minutos"):
            g._select([(key(t), 4) for t in ENDS], END + timedelta(seconds=1201))
        with self.assertRaisesRegex(g.Unavailable, "consecutivos"):
            g._select([(key(t), 4) for t in ENDS if t != ENDS[-2]], NOW)
        with TemporaryDirectory() as path, self.assertRaisesRegex(g.Unavailable, "nenhum quadro"):
            g.replay(path, NOW, {})
        with self.assertRaises(ValueError):
            g.frames(NOW.replace(tzinfo=None), {}, fetch=lambda *_: self.fail("sem rede"))


GRID = (6378137., 6356752.31414, 35786023., -75., -.151844, .000056, .151844, -.000056)
SITE = {"latitude": -22.9, "longitude": -43.2}


def sample(units="mm h-1", enterprise=False, flag=0, platform="GOES 19"):
    import h5py
    import numpy as np

    buffer = BytesIO()
    with h5py.File(buffer, "w") as data:
        data.attrs.update(dataset_name=Path(key(END)).name, platform_ID="G19",
                          production_data_source="Realtime", time_coverage_end=END.isoformat(),
                          time_coverage_start=(END-timedelta(seconds=570)).isoformat())
        if enterprise:
            data.attrs.update(dataset_name=Path(new_key(END)).name, platform=platform, instrument="ABI",
                              scene_id="Full Disk", production_environment="prod")
        projection = data.create_dataset("goes_imager_projection", data=0)
        projection.attrs.update(sweep_angle_axis="x", grid_mapping_name="geostationary",
                                latitude_of_projection_origin=0, longitude_of_projection_origin=GRID[3],
                                semi_major_axis=GRID[0], semi_minor_axis=GRID[1], perspective_point_height=GRID[2])
        for name, offset, step in (("x", GRID[4], GRID[5]), ("y", GRID[6], GRID[7])):
            axis = data.create_dataset(name, data=np.arange(g.SIDE))
            axis.attrs.update(add_offset=offset, scale_factor=step, units="rad")
        shape = (g.SIDE, g.SIDE)
        flags = data.create_dataset("DQF", shape, dtype="i1" if enterprise else "u1", chunks=True)
        flags.attrs.update(flag_meanings="good_quality_qf bad_quality_qf", flag_values=[0, 1], _FillValue=255)
        rate = data.create_dataset("RRQPE", shape, dtype="i2" if enterprise else "u2", chunks=True)
        rate.attrs.update(units=units, standard_name="rainfall_rate", grid_mapping="goes_imager_projection",
                          scale_factor=.1, add_offset=0, _FillValue=65535, valid_range=[0, 65530])
        row, col, _ = g._indices(SITE, GRID)
        if enterprise:
            rate.attrs.update(ancillary_variables="DQF", _FillValue=-999, valid_range=[0, 1000])
            flags.attrs.update(_FillValue=-1, standard_name="status_flag",
                               long_name="Rainfall Rate - QPE output quality flags (0-No/1-Yes): Bit 0")
            flags[row[50, 50], col[50, 50]] = flag
        rate[row[50, 50], col[50, 50]] = 14
    return buffer.getvalue()


@skipUnless(find_spec("h5py") and find_spec("numpy"), "h5py e numpy opcionais")
class DecodeTests(TestCase):
    def test_enterprise_bitmask_units_and_identity(self):
        import numpy as np
        def read(**args):
            data = sample(enterprise=True, **args)
            scan = g._select([(new_key(t), len(data)) for t in ENDS], NOW)[-1]
            return g._decode(data, scan, {"p": SITE})[1]["p"][50, 50]
        self.assertAlmostEqual(read(), 1.4)
        self.assertTrue(np.isnan(read(flag=64)))
        with self.assertRaises(ValueError):
            read(platform="GOES 18")
        with self.assertRaises(ValueError):
            read(units="mm")

    def test_new_detection_does_not_count_previous_alerts_twice(self):
        from .goes_check import score
        dry, wet = {"p6": 0}, {"p6": .3}
        cases = [(6.,6.,wet), (6.,6.,dry), (6.,2.,dry), (0.,7.,dry), (0.,6.,wet)]
        result = score(cases,6,"p6")
        self.assertEqual((result["new_hits"], result["new_false"], result["still_missed"]), (1,1,1))

    def test_quality_masks(self):
        import numpy as np

        raw = np.array([0, 52, 65535, 65532, 12, 0, 8, 11, 22], dtype="u2")
        flags = np.array([0, 0, 0, 0, 1, 2, 255, 64, 0])
        inside = np.arange(9) < 8
        attrs = dict(_FillValue=65535, valid_range=[0, 65530], scale_factor=.1, add_offset=0)
        values = g._rates(raw, flags, attrs, inside)
        np.testing.assert_allclose(values[:2], [0, 5.2])
        self.assertTrue(np.isnan(values[2:]).all())

    def test_projection_and_orientation(self):
        row, col, ok = g._indices({"latitude": 0, "longitude": -75}, GRID)
        self.assertTrue(ok.all())
        self.assertAlmostEqual(row[50, 50], 2711.5, delta=.51)
        self.assertAlmostEqual(col[50, 50], 2711.5, delta=.51)
        self.assertAlmostEqual(row[100, 50] - row[0, 50], 100, delta=1)
        self.assertAlmostEqual(col[50, 100] - col[50, 0], 100, delta=1)

    def test_brazil_reference_pixel(self):
        # Inversa NOAA geostationary sweep-x, centro da célula perto do Rio.
        site = {"latitude": -22.8694187613, "longitude": -43.0082724318}
        row, col, ok = g._indices(site, GRID)
        self.assertTrue(ok.all())
        self.assertEqual((row[50, 50], col[50, 50]), (3893, 4201))

    def test_file_centers_missing_and_units(self):
        import numpy as np

        payload = sample()
        scan = g._select([(key(t), len(payload)) for t in ENDS], NOW)[-1]
        end, windows = g._decode(payload, scan, {"RJ": SITE, "fora": {"latitude": 0, "longitude": 110}})
        self.assertEqual(end, END)
        self.assertEqual(windows["RJ"].shape, (101, 101))
        self.assertAlmostEqual(windows["RJ"][50, 50], 1.4)
        self.assertTrue(np.isnan(windows["fora"]).all())
        payload = sample("mm")
        with self.assertRaisesRegex(ValueError, "unidade"):
            g._decode(payload, (*scan[:3], len(payload)), {})
