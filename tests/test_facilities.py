"""Check that a facility can rearrange the poster but not change its facts. Needs no fonts."""
from datetime import date
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from content import Content
from facility import KINDS, TABLES, Facility
import facility as facility_module
import facilities


class FacilityTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        for module in (facilities, facility_module):
            patcher = patch.object(module, 'FACILITIES', self.folder)
            patcher.start()
            self.addCleanup(patcher.stop)
        with patch('builtins.print'):
            facilities.create('test-farm', 'Cultivation', '')
        self.directory = self.folder / 'test-farm' / 'data'
        self.add('sites', 'list', 'https://example.com', 'Flower', '30', '2027-01-10', '')

    def add(self, name, *values):
        self.assertEqual(len(values), len(TABLES[name]))
        with (self.directory / f'{name}.tsv').open('a', encoding='utf-8') as stream:
            stream.write('\t'.join(values) + '\n')

    def see(self, name, subject='', match='', last='2027-01-10'):
        self.add('focus', 'list', name, subject, match, '2027-01-01', last, '')

    def open(self):
        return Facility(self.directory.parent)

    def test_every_kind_can_be_created_and_loaded(self):
        for kind in KINDS:
            with patch('builtins.print'):
                facilities.create(f'new-{kind.lower()}', kind, '')
            Content(Facility(self.folder / f'new-{kind.lower()}'))

    def test_an_empty_facility_draws_the_main_map(self):
        base, content = Content(), Content(self.open())
        self.assertEqual(content.on_map(), base.on_map())
        self.assertEqual(content.connectors, base.connectors)

    def test_a_layout_moves_plants_without_changing_facts(self):
        self.add('layout', 'purple_punch', 'Map', '0', '1')
        self.add('connectors', 'granddaddy_purple', 'purple_punch', 'Add')
        base, content = Content(), Content(self.open())
        self.assertEqual(content.on_map() - base.on_map(), {'purple_punch'})
        for key, row in base.entries.items():
            self.assertEqual({**content.entries[key], 'placement': ''}, {**row, 'placement': ''})
        self.assertEqual(content.links, base.links)

    def test_an_arrow_needs_a_recorded_relationship(self):
        self.add('connectors', 'blue_dream', 'runtz', 'Add')
        with self.assertRaisesRegex(SystemExit, 'blue_dream → runtz: no matching row in relationships.tsv'):
            Content(self.open())

    def test_a_turning_point_stays(self):
        self.add('layout', 'skunk1', 'Off', '', '')
        with self.assertRaisesRegex(SystemExit, 'skunk1 is a turning point'):
            Content(self.open())

    def test_only_current_plants_under_their_own_name_are_marked(self):
        self.see('Gelato', 'gelato', 'Same name')
        self.see('Runtz', 'runtz', 'Same name', '2027-01-02')
        self.see('Grape Canyon Zkittlez', 'zkittlez', 'Descendant')
        self.see('Mystery')
        content = Content(self.open())
        self.assertEqual(content.marked, {'gelato'})
        self.assertEqual(self.open().mark_label(), 'Star: grown here, January 2027')

    def test_unknown_plants_are_refused(self):
        self.see('Made Up', 'made_up', 'Same name')
        with self.assertRaisesRegex(SystemExit, "unknown IDs \\['made_up'\\]"):
            Content(self.open())

    def test_status_lists_overdue_sites_and_unmatched_names(self):
        self.see('Mystery')
        self.see('Purple Punch', 'purple_punch', 'Same name')
        self.assertNotIn('https://example.com', '\n'.join(facilities.report(self.open(), Content(), date(2027, 2, 8))))
        lines = '\n'.join(facilities.report(self.open(), Content(), date(2027, 2, 9)))
        self.assertIn('Menu due for another look, last read 2027-01-10: https://example.com', lines)
        self.assertIn('Not in our records (1): Mystery', lines)

    def test_check_catches_a_poster_that_was_not_rebuilt(self):
        content, item = Content(), self.open()
        with self.assertRaisesRegex(SystemExit, 'no usable manifest'):
            facilities.check(content)
        inputs = facilities.facility_inputs(item, facilities.shared_digest(content))
        (self.directory / 'manifest.json').write_text(json.dumps({'inputs': inputs}), encoding='utf-8')
        self.assertEqual([found.id for found in facilities.check(content)], ['test-farm'])
        self.see('Gelato', 'gelato', 'Same name')
        with self.assertRaisesRegex(SystemExit, 'not rebuilt since a change to focus.tsv'):
            facilities.check(content)
        (self.directory / 'manifest.json').write_text(json.dumps({'inputs': {**inputs, 'shared data and code': 'old'}}), encoding='utf-8')
        with self.assertRaisesRegex(SystemExit, 'shared data and code'):
            facilities.check(content)

    def write_menu(self, *names, when=1800000000):  # 15 January 2027, after the first list was read.
        menu = self.folder / 'test-farm' / 'menu.txt'
        menu.write_text('\n'.join(names) + '\n', encoding='utf-8')
        os.utime(menu, (when, when))
        return facilities.read_menu(self.open(), Content())

    def test_a_menu_ignores_case_spaces_and_comments(self):
        facility = self.write_menu('# A comment', 'BLUE-DREAM', '', '  the   soap ', 'Blue Dream Haze')
        rows = {row['name']: (row['subject_id'], row['match']) for row in facility.current()}
        self.assertEqual(rows, {'BLUE-DREAM': ('blue_dream', 'Same name'), 'the soap': ('the_soap', 'Same name'),
                                'Blue Dream Haze': ('', '')})

    def test_a_plant_that_leaves_the_menu_loses_its_star(self):
        self.see('Gelato', 'gelato', 'Same name')
        facility = self.write_menu('Runtz')
        self.assertEqual(facility.marked(), {'runtz'})
        self.assertEqual([row['name'] for row in facility.focus], ['Gelato', 'Runtz'])

    def test_a_hand_match_survives_a_new_menu(self):
        self.see('Sunset Sherbet', 'sherbert', 'Same name')
        self.assertEqual(self.write_menu('Sunset Sherbet', 'Runtz').marked(), {'sherbert', 'runtz'})

    def test_an_older_menu_file_does_not_turn_back_the_date(self):
        self.see('Gelato', 'gelato', 'Same name')
        facility = self.write_menu('Gelato', 'Runtz', when=1700000000)
        self.assertEqual({row['last_seen'] for row in facility.current()}, {'2027-01-10'})

    def test_only_a_misspelling_gets_a_suggestion(self):
        base = Content()
        self.assertEqual(facilities.likely('Purple Octain', base), 'Purple Octane')
        for other in ('Chocolate Diamond Biscotti', 'Mystery Kush', 'MAC Stomper', 'Blue Zushi'):
            self.assertEqual(facilities.likely(other, base), '')

    def test_plants_are_placed_again_only_when_the_request_changes(self):
        self.see('Gelato', 'gelato', 'Same name')
        base = Content()
        before = facilities.request(self.open(), base)
        self.assertEqual(before, facilities.request(self.open(), base))
        self.see('Runtz', 'runtz', 'Same name')
        self.assertNotEqual(before, facilities.request(self.open(), base))

    def test_a_poster_that_no_longer_fits_is_arranged_again(self):
        base, calls = Content(), []
        def build(*_):
            calls.append('build')
            if calls == ['build']:
                raise SystemExit('no path')
        (self.directory / 'placed.txt').write_text(facilities.request(self.open(), base), encoding='utf-8')
        with patch.object(facilities, 'build', build), patch('builtins.print'), \
                patch.object(facilities, 'fit', lambda one: calls.append('fit') or one):
            facilities.rebuild(self.open(), base, '')
        self.assertEqual(calls, ['build', 'fit', 'build'])

    def test_one_failure_does_not_stop_the_others_and_an_old_menu_only_warns(self):
        def rebuild(one, *_):
            if one.id == 'bad':
                raise SystemExit('broken')
            return one
        with patch('builtins.print') as shown, patch.object(facilities, 'rebuild', rebuild):
            facilities.create('bad', 'Retail', '')
            with self.assertRaisesRegex(SystemExit, '1 of 2'):
                facilities.rebuild_all([Facility(self.folder / 'bad'), self.open()])
        said = '\n'.join(str(call.args[0]) for call in shown.call_args_list)
        self.assertIn('bad: FAILED. broken', said)
        self.assertIn('test-farm: MENU DUE', said)

    def test_a_bad_name_or_kind_is_explained(self):
        for name, kind, reason in (('River Road', 'Retail', 'hyphens'), ('../out', 'Retail', 'hyphens'), ('ok', 'Shop', 'KIND')):
            with self.assertRaisesRegex(SystemExit, reason):
                facilities.create(name, kind, '')

    def test_status_lists_old_plant_sources(self):
        self.see('Gelato', 'gelato', 'Same name')
        base = Content()
        read = max(base.sources[key]['read_date'] for key in base.cultivars['gelato']['sources'].split(','))
        self.assertEqual(facilities.old_sources(self.open(), base, date.fromisoformat(read)), [])
        self.assertIn('leafly_gelato', facilities.old_sources(self.open(), base, date(2028, 1, 1)))

    def test_a_paused_facility_is_skipped(self):
        path = self.directory / 'settings.tsv'
        path.write_text(path.read_text(encoding='utf-8').replace('Active', 'Paused'), encoding='utf-8')
        self.assertEqual(facilities.check(Content()), [])
