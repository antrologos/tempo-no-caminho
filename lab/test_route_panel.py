"""Testa o desenho complementar contra os cadastros usados pelo cálculo operacional."""
from collections import Counter
from pathlib import Path
from unittest import TestCase

from . import operational, sources
from .route_eval import ROUTES
from .route_panel import EXPANDED


class RoutePanelTests(TestCase):
    def test_distinct_instruments_and_geography(self):
        sites = {}
        for panel in (sources.STATIONS, sources.CEMADEN):
            self.assertIn(panel.name, operational.NETWORK)
            sites.update((p["point_id"], p) for p in sources.read_panel(panel))
        base = {pid for _, stops in ROUTES for pid, _ in stops}
        seen = set(base)
        states = set()
        regions, networks = Counter(), Counter()
        self.assertEqual(len(EXPANDED), 14)
        for name, stops in EXPANDED:
            with self.subTest(route=name):
                self.assertEqual(len(stops), 2)
                points = [sites[pid] for pid, _ in stops]
                self.assertEqual(name, " → ".join(p["name"].split(" · ")[0] for p in points))
                self.assertEqual(points[0]["region"], points[1]["region"])
                regions[points[0]["region"]] += 1
                for pid, offset in stops:
                    self.assertNotIn(pid, seen)
                    self.assertIs(type(offset), int)
                    seen.add(pid)
                    states.add(sites[pid]["uf"])
                    networks[pid[:2]] += 1
                self.assertEqual(stops[0][1], 0)
                self.assertIn(stops[1][1], range(1, 6))
                # Controle de escala geográfica, não uma estimativa de velocidade na estrada.
                km = sources.distance(points[0], points[1]["latitude"], points[1]["longitude"])
                self.assertTrue(25 <= km / stops[1][1] <= 65)
        self.assertEqual(len(states), 15)
        self.assertEqual(len(regions), 5)
        self.assertGreaterEqual(min(regions.values()), 2)
        self.assertEqual(networks, {"CM": 17, "IN": 11})

    def test_published_design_matches_identifiers_and_hours(self):
        table = Path(__file__).with_name("ROTAS_ADICIONAIS.md").read_text(encoding="utf8")
        for name, stops in EXPANDED:
            cells = " | ".join(f"{pid} (+{offset} h)" for pid, offset in stops)
            self.assertIn(f"| {name} | {cells} |", table)
