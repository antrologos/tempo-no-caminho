"""Cenários sintéticos para a análise alternativa de zeros prolongados."""
import json
import unittest

import numpy as np

from .sensitivity import exclude_suspect


START = int(np.datetime64("2024-01-01T00", "h").astype(int))
TURN = int(np.datetime64("2025-01-01T00", "h").astype(int))


class SensitivityTests(unittest.TestCase):
    def test_threshold_gaps_and_no_mutation(self):
        obs = np.zeros((4, 2163), dtype=np.float32)
        obs[:, -1] = .2
        obs[0, 2159] = .4
        obs[1, 2160] = .3
        obs[2, 1000] = np.nan
        obs[3, 0] = 1
        obs.flags.writeable = False
        expected = obs.copy()
        expected[1, :2160] = np.nan
        expected[3, 1:-1] = np.nan
        result, stats = exclude_suspect(START, obs)
        self.assertFalse(np.shares_memory(obs, result))
        self.assertEqual(result.dtype, obs.dtype)
        np.testing.assert_array_equal(result, expected)
        self.assertEqual(stats["long_runs"], 2)
        self.assertEqual(stats["long_run_hours"], 4321)
        self.assertEqual(stats["excluded_hours"], 4321)
        self.assertEqual(stats["affected_stations"], 2)
        self.assertEqual(stats["zero_station_years"], 0)
        self.assertEqual(json.loads(json.dumps(stats, allow_nan=False)), stats)

    def test_sparse_zero_years_skip_missing_and_keep_rain(self):
        obs = np.array([[0, np.nan, .2, 0], [1, 0, 0, np.nan], [np.nan] * 4, [0] * 4])
        result, stats = exclude_suspect(TURN - 2, obs)
        expected = obs.copy()
        expected[0, 0] = expected[1, 2] = np.nan
        expected[3] = np.nan
        np.testing.assert_array_equal(result, expected)
        self.assertEqual(set(stats["by_year"]), {"2024", "2025"})
        self.assertEqual(stats["zero_station_years"], 4)
        self.assertEqual(stats["affected_stations"], 3)
        self.assertEqual(stats["excluded_hours"], 6)
        for year in stats["by_year"].values():
            self.assertEqual(year["excluded_hours"], 3)
            self.assertEqual(year["zero_station_years"], 2)

    def test_unbroken_run_spans_calendar_year(self):
        obs = np.zeros((1, 2162))
        obs[0, [0, -1]] = 1
        result, stats = exclude_suspect(TURN - 1081, obs)
        self.assertTrue(np.isnan(result[0, 1:-1]).all())
        self.assertEqual(stats["long_runs"], 1)
        self.assertEqual(stats["zero_station_years"], 0)
        self.assertEqual(stats["excluded_hours"], 2160)
        for year in stats["by_year"].values():
            self.assertEqual(year["long_run_hours"], 1080)

    def test_overlap_counted_only_once(self):
        obs = np.zeros((1, 8785))
        obs[0, -1] = .2
        result, stats = exclude_suspect(START, obs)
        self.assertEqual(result[0, -1], .2)
        self.assertTrue(np.isnan(result[0, :-1]).all())
        self.assertEqual(stats["zero_station_years"], 1)
        self.assertEqual(stats["overlap_hours"], 8784)
        self.assertEqual(stats["excluded_hours"], 8784)
        self.assertEqual(stats["by_year"]["2025"]["excluded_hours"], 0)


if __name__ == "__main__":
    unittest.main()
