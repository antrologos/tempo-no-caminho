import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError
from io import BytesIO

from . import gefs


class ArchiveTests(unittest.TestCase):
    def test_block_rotation_and_reproducible_budget(self):
        rows=list(gefs.periods(date(2024,1,1),date(2026,11,30)))
        self.assertEqual(len(set(rows)),574)
        self.assertEqual(sum(h==24 for d,h in rows),153)
        self.assertTrue(all(d.weekday()==0 and h%6==0 and 12<=h<=78 for d,h in rows))
        with self.assertRaises(ValueError):
            list(gefs.periods(date(2000,1,1),date(2026,11,30)))

    def test_match_interval_units_and_member(self):
        idx=b'1:10:d=2024010100:APCP:surface:18-24 hour acc fcst:ens mean\n2:234:next'
        d=date(2024,1,1)
        self.assertEqual(gefs.bounds(idx,d,24),(10,234))
        for variant in [idx.replace(b'18-',b'0-'),idx.replace(b'mean',b'spread'),
                        idx.replace(b'234',b'8'),idx+b'\n'+idx,idx.splitlines()[0]]:
            with self.assertRaises(ValueError):
                gefs.bounds(variant,d,24)

    def test_no_retry_on_throttling(self):
        for status in [429,503]:
            err=HTTPError('https://example.org',status,'busy',{},BytesIO(b'SlowDown'))
            with TemporaryDirectory() as tmp, patch.object(gefs,'read',side_effect=err) as get:
                with self.assertRaises(HTTPError):
                    gefs.fetch(date(2025,1,6),24,Path(tmp))
                get.assert_called_once()
