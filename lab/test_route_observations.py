"""Revisões dos instrumentos e explicações das lacunas, sem rede."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from . import collect, sources as s
from .route_observations import LABELS, missing_index, missing_reason
from .science.archive import batches, utc

H = collect.HOUR
END = utc("2026-12-19T14:00:00Z")


class MissingObservationTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.sites = {p["point_id"]: dict(p, network=source)
                      for source, panel in (("INMET", s.STATIONS), ("CEMADEN", s.CEMADEN))
                      for p in s.read_panel(panel) if p["point_id"] in ("IN81680", "CM9726")}

    def save(self, name, *, at=END, point="IN81680", **updates):
        site = self.sites[point]
        inmet = site["network"] == "INMET"
        kind = site["network"].lower()
        row = dict(point_id=point, station_id=site.get("wmo_id") or site["station_id"],
                   kind="observation", source=site["network"], model="automatic" if inmet else "pluviometro",
                   retrieved_at=s.iso(at), valid_at=s.iso(END), interval_start=s.iso(END-H),
                   duration_minutes=60, distance_km=0, elevation_delta_m=0 if inmet else None,
                   latitude=site["latitude"], longitude=site["longitude"],
                   station_lat=site["latitude"], station_lon=site["longitude"],
                   quality="partial", values={"temperature_c": 22, "precipitation_mm": None})
        row.update(updates)
        collect.save(self.root/f"{kind}-{name}.json", kind, [row], [], [], at,
                     panel=s.STATIONS if inmet else s.CEMADEN)

    def index(self, at=END+5*H):
        files, _ = batches(self.root, END-H, END+6*H, Counter())
        return missing_index(files, END, at, self.sites)

    def test_delay_is_distinct_from_empty_report(self):
        self.save("01", quality="missing")
        index = self.index()
        self.assertEqual(missing_reason(index, "IN81680", END, END+H), "empty")
        self.assertEqual(missing_reason(index, "CM9726", END, END+119*H/60), "pending")
        self.assertEqual(missing_reason(index, "CM9726", END, END+2*H), "no_report")
        self.assertEqual(missing_reason(index, "CM9726", END, END), "unknown")

    def test_revisions_before_cutoff_only(self):
        self.save("01")
        self.save("02", at=END+H, quality_flags={"rain": True}, values={"precipitation_mm": 0})
        self.save("03", at=END+2*H, quality="ok", values={"precipitation_mm": 0})
        self.save("04", at=END+3*H, quality="missing")
        self.save("05", at=END+4*H, available_at=s.iso(END+5*H), quality="suspect")
        for i, expected in enumerate(("missing_field", "rejected", "unknown", "empty", "empty"), 1):
            self.assertIn(expected, LABELS)
            self.assertEqual(self.index(END+i*H)["IN81680", END], expected)

    def test_ambiguous_revisions(self):
        self.save("01", quality="suspect")
        self.save("02", quality="missing")
        self.assertEqual(self.index()["IN81680", END], "unknown")

    def test_incompatible_reports(self):
        for i, update in enumerate((dict(station_id="vizinha"), dict(duration_minutes=30),
                                    dict(observed_at=s.iso(END-H)), dict(values={"precipitation_mm": -1}),
                                    dict(values={"precipitation_mm": True}))):
            with self.subTest(update=update):
                self.save(str(i), at=END+i*H, **update)
                self.assertEqual(self.index()["IN81680", END], "invalid")

    def test_cemaden_requires_colocated_instrument(self):
        self.save("01", point="CM9726", quality="suspect")
        self.assertEqual(self.index()["CM9726", END], "rejected")
        self.save("02", point="CM9726", at=END+H, station_lat=0)
        self.assertEqual(self.index()["CM9726", END], "invalid")
