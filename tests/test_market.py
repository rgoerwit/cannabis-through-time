"""Check that recognition, availability and descendant listings stay distinct."""
from pathlib import Path
import sys
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import Content


class MarketTests(TestCase):
    def setUp(self):
        self.content = Content()

    def test_descendant_listings_do_not_qualify_the_parent_as_leading(self):
        self.content.entries['mac']['placement'] = 'Map'  # Kept off the poster, but still a clear example.
        self.content.market = [row for row in self.content.market if (row['cultivar_id'], row['match']) != ('mac', 'Same name')]
        with self.assertRaisesRegex(SystemExit, 'entry mac: Leading needs.*Same name'):
            self.content._check_reasons()

    def test_an_official_list_is_not_a_sale(self):
        self.assertNotIn('finola', self.content.on_sale())
        self.assertIn('blue_dream', self.content.on_sale())

    def test_an_old_ranking_is_not_a_current_sale(self):
        self.assertIn('headset2020', {row['source'] for row in self.content.market if row['cultivar_id'] == 'purple_punch'})
        self.assertNotIn('purple_punch', self.content.on_sale())

    def test_an_award_qualifies_as_leading_without_a_sale_mark(self):
        self.assertEqual(self.content.entries['mimosa']['reason'], 'Leading')
        self.assertNotIn('mimosa', self.content.on_sale())
