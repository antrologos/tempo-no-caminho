"""Fotografias operacionais sintéticas para o corte comum das duas horas."""
from datetime import timedelta
import unittest

from . import test_extremes as examples
from .short_storm_reference import HOUR, reference


FIRST = examples.END - 2 * HOUR
FIRST_KEY = (examples.POINT, FIRST + HOUR, 1)
SECOND_KEY = (examples.POINT, FIRST, 2)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.archive = examples.ExtremeTests()
        self.addCleanup(self.archive.doCleanups)
        self.archive.setUp()

    def baseline(self, first=FIRST, cutoff=examples.END + HOUR):
        return reference(self.archive.data, first, cutoff)[1]

    def test_each_horizon_uses_its_own_decision_even_without_observation(self):
        self.archive.snapshot(.1, ahead=4)
        self.archive.snapshot(.2, ahead=2.5, delay=timedelta(minutes=24))
        # Gerada um segundo após o corte da segunda hora, antes do corte da primeira.
        self.archive.snapshot(.3, ahead=2.25, delay=timedelta(minutes=9, seconds=1))
        self.archive.snapshot(.4, ahead=2, delay=timedelta(minutes=31))
        expected = {FIRST_KEY: .3, SECOND_KEY: .2}
        self.assertEqual(self.baseline(), expected)
        self.archive.observe(9.)
        self.assertEqual(self.baseline(), expected)

    def test_missing_probability_does_not_fall_back_to_earlier_forecast(self):
        self.archive.snapshot(0, ahead=4)
        self.archive.snapshot(None, ahead=2, delay=timedelta(minutes=1))
        self.assertEqual(self.baseline(), {SECOND_KEY: 0.})

    def test_end_is_exclusive_and_first_is_inclusive(self):
        self.archive.snapshot(.1, ahead=4)
        self.assertEqual(self.baseline(cutoff=examples.END), {})
        result = self.baseline(first=FIRST + HOUR, cutoff=examples.END + timedelta(seconds=1))
        self.assertEqual(result, {FIRST_KEY: .1})

    def test_rejects_inconsistent_archived_references(self):
        self.archive.snapshot(.3, corrupt_ref=True)
        with self.assertRaises(ValueError):
            self.baseline()
