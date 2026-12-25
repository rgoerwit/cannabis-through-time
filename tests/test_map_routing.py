"""Exercise map arrow approaches without the print fonts or renderer."""
from pathlib import Path
import sys
from unittest import TestCase


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from map_routing import Router, check_arrivals, check_fan


class MapRoutingTests(TestCase):
    cards = {
        'upper': (16, 16, 40, 32),
        'lower': (16, 112, 40, 32),
        'target': (120, 64, 48, 32),
        'next': (192, 88, 32, 32),
    }
    bounds = (0, 0, 256, 168)

    def test_naming_diamond_fits_after_the_bend(self):
        router = Router(self.cards, self.bounds, 8)
        points = router.route('upper', 'target', 'Naming')
        (before_x, before_y), (tip_x, tip_y) = points[-2:]
        self.assertEqual(before_y, tip_y)
        self.assertGreaterEqual(tip_x - before_x, 22)
        check_arrivals([('upper', 'target', 'Naming', points)], self.cards)

    def test_two_arrivals_keep_separate_ports_and_clear_approaches(self):
        router = Router(self.cards, self.bounds, 8, [('target', 'Reported'), ('target', 'Strong')])
        first = router.route('upper', 'target', 'Reported')
        second = router.route('lower', 'target', 'Strong')
        self.assertGreaterEqual(abs(first[-1][1] - second[-1][1]), 16)
        check_arrivals([('upper', 'target', 'Reported', first), ('lower', 'target', 'Strong', second)], self.cards)

    def test_routes_from_one_card_share_a_trunk(self):
        router = Router(self.cards, self.bounds, 8)
        first = router.route('upper', 'target', 'Reported')
        second = router.route('upper', 'next', 'Reported')
        self.assertEqual(first[0], second[0])
        check_arrivals([('upper', 'target', 'Reported', first), ('upper', 'next', 'Reported', second)], self.cards)

    def test_a_different_line_style_keeps_its_own_path(self):
        router = Router(self.cards, self.bounds, 8)
        first = router.route('upper', 'target', 'Reported')
        second = router.route('upper', 'next', 'Disputed')
        self.assertNotEqual(first[0], second[0])

    def test_audit_rejects_short_or_wrongly_oriented_approach(self):
        for points in (
            [(56, 40), (104, 40), (104, 80), (117, 80)],
            [(56, 40), (117, 40), (117, 80)],
            [(56, 40), (144, 40), (144, 80), (117, 80)],
        ):
            with self.subTest(points=points), self.assertRaisesRegex(SystemExit, 'longer rightward approach'):
                check_arrivals([('upper', 'target', 'Naming', points)], self.cards)

    def test_audit_rejects_heads_on_adjacent_ports(self):
        routes = [
            ('upper', 'target', 'Reported', [(56, 40), (88, 40), (88, 80), (117, 80)]),
            ('lower', 'target', 'Reported', [(56, 128), (96, 128), (96, 88), (117, 88)]),
        ]
        with self.assertRaisesRegex(SystemExit, 'head overlaps the head'):
            check_arrivals(routes, self.cards)

    def test_audit_rejects_shaft_crossing_the_head(self):
        routes = [
            ('upper', 'target', 'Reported', [(56, 40), (88, 40), (88, 80), (117, 80)]),
            ('lower', 'next', 'Strong', [(56, 128), (112, 128), (112, 80), (168, 80), (168, 104), (189, 104)]),
        ]
        with self.assertRaisesRegex(SystemExit, 'upper → target: the head needs clearance from lower → next'):
            check_arrivals(routes, self.cards)

    def test_route_goes_around_a_turning_point_number(self):
        plain = Router(self.cards, self.bounds, 8).route('upper', 'target', 'Strong')
        corner_x, corner_y = plain[1]
        marker = (corner_x, corner_y + 8, 6)
        with self.assertRaisesRegex(SystemExit, 'runs into a turning-point number'):
            check_arrivals([('upper', 'target', 'Strong', plain)], self.cards, [marker])
        points = Router(self.cards, self.bounds, 8, markers=[marker]).route('upper', 'target', 'Strong')
        check_arrivals([('upper', 'target', 'Strong', points)], self.cards, [marker])

    def test_lineage_card_arrows_stay_apart_and_inside_the_box(self):
        check_fan('row', [93, 100, 107], 100, 20, 6)
        with self.assertRaisesRegex(SystemExit, 'arrowheads overlap'):
            check_fan('row', [98, 102], 100, 20, 6)
        with self.assertRaisesRegex(SystemExit, 'misses its box'):
            check_fan('row', [88, 100], 100, 20, 6)
