"""Garantias do cache que une os boletins NOAA em um único commit."""
from datetime import datetime, timedelta
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import agora, sources as s

NOW = datetime(2026, 12, 20, 0, 3, tzinfo=s.UTC)
MIN = timedelta(minutes=1)


def glm(age=0, lag=1, **changes):
    generated = NOW - age * MIN
    end = generated - MIN
    data = dict(schema=1, source=agora.glm.SOURCE, generated_at=s.iso(generated),
                window_start=s.iso(end-10*MIN), window_end=s.iso(end),
                latest_at=s.iso(generated-lag*MIN), flashes=[], received=30,
                expected=30, coverage="complete")
    return {**data, **changes}


def metar(age=0, lag=15, **changes):
    generated = NOW - age * MIN
    data = dict(schema=1, source="NOAA-AWC", generated_at=s.iso(generated),
                stations=[{"observed_at": s.iso(generated-lag*MIN)}])
    return {**data, **changes}


def put(folder, lightning=None, visibility=None):
    for name, doc in (("lightning", lightning), ("visibility", visibility)):
        if doc is not None:
            folder.joinpath(name + ".json").write_text(json.dumps(doc) + "\n")


class CacheTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.old = Path(tmp.name) / "old"
        self.new = Path(tmp.name) / "new"
        self.old.mkdir()
        self.new.mkdir()

    def select(self, requested=agora.CHANNELS):
        return agora.select(self.old, self.new, requested, NOW, StringIO())

    def same(self, name):
        self.assertEqual((self.old / name).read_bytes(), (self.new / name).read_bytes())

    def test_fresh_cache_deduplicates_and_checks_each_channel(self):
        self.assertEqual(agora.due(self.old, NOW), list(agora.CHANNELS))
        put(self.old, glm(7), metar(7))
        self.assertEqual(agora.due(self.old, NOW), [])
        self.assertEqual(self.select([]), (False, []))
        put(self.old, visibility=metar(8))
        self.assertEqual(agora.due(self.old, NOW), ["visibility"])
        put(self.old, glm(5, lag=5, received=9, coverage="partial"), metar(1))
        self.assertEqual(agora.due(self.old, NOW), ["lightning"])
        put(self.new, glm())
        self.assertEqual(self.select(["lightning"]), (True, []))
        self.same("visibility.json")

    def test_no_flashes_and_only_foreign_stations_can_be_valid(self):
        record = ["SAEZ", "AR", -34, -58, 20, int(NOW.timestamp()), "METAR", 800, "", "", True]
        put(self.new, glm(), metar(stations=[], international=[record]))
        self.assertEqual(self.select(), (True, []))

    def test_fallback_per_source_without_rewriting_generation(self):
        put(self.old, glm(80), metar(80))
        put(self.new, glm(), metar(stations=[], error="OSError"))
        self.assertEqual(self.select(), (True, ["visibility"]))
        self.same("visibility.json")
        put(self.new, glm(coverage="unavailable", received=0, latest_at=None), metar())
        self.assertEqual(self.select(), (True, ["lightning"]))
        self.same("lightning.json")

    def test_no_publication_when_both_failed_or_unreadable(self):
        put(self.old, glm(15), metar(15))
        (self.new / "lightning.json").write_text("{")
        self.assertEqual(self.select(), (False, list(agora.CHANNELS)))
        self.same("visibility.json")
        self.same("lightning.json")

    def test_first_install_requires_both(self):
        put(self.new, glm())
        self.assertEqual(self.select(), (False, ["visibility"]))

    def test_new_generation_cannot_conceal_older_observations(self):
        put(self.old, glm(8), metar(8))
        put(self.new, glm(lag=10, received=1, coverage="partial"), metar(lag=24))
        self.assertEqual(self.select(), (False, list(agora.CHANNELS)))
        self.same("lightning.json")
        self.same("visibility.json")

    def test_reject_invalid_or_expired_replacement(self):
        put(self.old, glm(60), metar(60))
        for lightning, visibility in (
            (glm(19), metar(lag=60)),
            (glm(-1), metar(-1)),
            (glm(expected=0), metar(stations=[])),
            (glm(source="outra"), metar(lag=-1)),
        ):
            put(self.new, lightning, visibility)
            self.assertEqual(self.select(), (False, list(agora.CHANNELS)))
            self.same("lightning.json")
            self.same("visibility.json")
