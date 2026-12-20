"""Rodadas independentes das 12 UTC. Testes sintéticos sem acesso externo."""
import asyncio
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import AsyncMock, patch

import numpy as np

from . import wn_series as series


class FreshTests(TestCase):
    def test_thursdays_and_exact_leads(self):
        pairs = ((12, 48), (18, 57), (30, 69), (39, 78))
        thursdays = np.arange(np.datetime64("2026-07-02T12"), np.datetime64("2026-11-27T00"),
                              np.timedelta64(7, "D"))
        schedule = list(series.fresh_calendar())
        self.assertEqual(len(thursdays), 22)
        self.assertEqual(schedule, [(t, h) for i, t in enumerate(thursdays) for h in pairs[i % 4]])
        self.assertEqual(len(set(schedule)), 44)
        self.assertTrue(all(t + np.timedelta64(h, "h") < series.CUTOFF for t, h in schedule))
        self.assertFalse(set(t for t, _ in schedule) & set(t for t, _ in series.calendar()))
        self.assertEqual(len(list(series.calendar())), 94)

    def test_cache_distinguishes_hour_and_preserves_existing_names(self):
        folder = Path("cache")
        old = series.cache_paths(folder, np.datetime64("2026-07-02T00"), 12)
        new = series.cache_paths(folder, np.datetime64("2026-07-02T12"), 12)
        self.assertEqual(old, [folder/"2026-07-02-12-mean.npy", folder/"2026-07-02-12-p90.npy"])
        self.assertFalse(set(old) & set(new))

    def test_fresh_selects_requested_indices_and_replays_cached_pairs(self):
        plan = tuple(series.fresh_calendar())[:2]
        source = SimpleNamespace(store=object())
        sites = np.array(["A1"]), np.array([-10.1]), np.array([-50.2])
        with TemporaryDirectory() as tmp, patch.object(series.wn3, "stations", return_value=sites), \
             patch.object(series, "fresh_calendar", return_value=plan), \
             patch.object(series, "open_archive", return_value=(source, {plan[0][0]: 730}, (0, 5))) as open_, \
             patch.object(series, "fetch", new_callable=AsyncMock) as fetch, \
             patch.object(series, "decode_prefix", return_value=np.ones(1, np.float32)):
            cache = Path(tmp)
            output = cache / "pairs.npz"
            series.collect(None, cache, output, fresh=True)
            open_.assert_called_once_with(plan)
            keys = [call.args[1] for call in fetch.await_args_list]
            self.assertCountEqual(keys, [f"precipitation_surface/c/730/{i}/{h-1}/0/0"
                                         for _, h in plan for i in (0, 5)])
            self.assertEqual(fetch.await_args_list[0].args[2], [1_320_000_000])
            replay = cache / "replay.npz"
            series.collect(None, cache, replay, fresh=True, offline=True)
            self.assertEqual(output.read_bytes(), replay.read_bytes())
            self.assertEqual(fetch.await_count, 4)
            with np.load(replay, allow_pickle=False) as saved:
                self.assertEqual(saved["snapshot_id"].item(), series.SNAPSHOT)
                np.testing.assert_array_equal(saved["init_time"], [t for t, h in plan])
                np.testing.assert_array_equal(saved["lead_hour"], [12, 48])

    @skipUnless(find_spec("zarr"), "Dependência opcional da coleta")
    def test_budget_charged_even_when_range_is_interrupted(self):
        store = SimpleNamespace(getsize=AsyncMock(return_value=100), get=AsyncMock(side_effect=OSError))
        with TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "remaining"
            budget = [100]
            with self.assertRaises(OSError):
                asyncio.run(series.fetch(store, "key", budget, ledger))
            self.assertEqual(int(ledger.read_text()), 44)
            with self.assertRaises(ValueError):
                asyncio.run(series.fetch(store, "key", [int(ledger.read_text())], ledger))
            self.assertEqual(store.get.await_count, 1)
