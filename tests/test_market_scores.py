"""Check the rules in docs/market-scoring.md on small invented surveys."""
from pathlib import Path
import sys
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from market_scores import breeding_scores, sales_scores


def seen(plant, signal='Orders', source='a', market='US', rank='1', date='2026-12', match='Same name', name='', form='Flower'):
    return {'observed_on': date, 'source': source, 'signal': signal, 'name': name or plant, 'cultivar_id': plant,
            'match': match, 'market': market, 'rank': rank, 'form': form}


def plant(parents='', ancestors='', basis='Seller'):
    return {'parents': parents, 'ancestors': ancestors, 'pedigree_basis': basis}


class SalesTests(TestCase):
    def test_one_publisher_counts_once(self):
        states = [seen('x', market=state) for state in ('Ohio', 'Maine', 'Texas', 'Utah')]
        self.assertEqual(sales_scores([seen('x', rank='5')]), {'x': 2})
        self.assertEqual(sales_scores([seen('x', rank='5'), *states]), {'x': 3})
        self.assertEqual(sales_scores([seen('x'), seen('x', 'Sales', 'b', 'Ohio')]), {'x': 4})

    def test_shelf_points_are_capped(self):
        menus = [seen('x', 'Store menu', source, '', '') for source in 'abc']
        self.assertEqual(sales_scores(menus), {'x': 2})

    def test_old_rows_awards_descendants_and_hemp_seed_earn_nothing(self):
        rows = [seen('new', 'Store menu'), seen('old', date='2024-12'), seen('won', 'Award'),
                seen('parent', match='Descendant'), seen('hemp', 'Seed catalog', form='Hemp seed')]
        self.assertEqual(sales_scores(rows), {'new': 1})


class BreedingTests(TestCase):
    def test_parents_get_one_point_and_older_ancestors_half(self):
        roster = {'a': plant(basis='Unknown'), 'b': plant('a'), 'c': plant('b')}
        self.assertEqual(breeding_scores(roster, [seen('c')]), {'b': 1, 'a': .5})

    def test_a_disputed_step_halves_credit_once(self):
        roster = {'a': plant(basis='Unknown'), 'b': plant('a', basis='Disputed'), 'c': plant('b', basis='Disputed')}
        self.assertEqual(breeding_scores(roster, [seen('c')]), {'b': .5, 'a': .25})

    def test_a_descendant_listing_is_a_child_and_repeats_count_once(self):
        listing = [seen('a', match='Descendant', name=name) for name in ('A Punch', 'a punch')]
        self.assertEqual(breeding_scores({'a': plant(basis='Unknown')}, listing), {'a': 1})
