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
import fit_facility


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
        self.sites = self.directory / 'sites.tsv'
        self.sites.write_text('\t'.join(TABLES['sites']) + '\n', encoding='utf-8')
        self.add('sites', 'list', 'https://example.com', 'Flower', '30', '2026-06-10', '')

    def add(self, name, *values):
        self.assertEqual(len(values), len(TABLES[name]))
        with (self.directory / f'{name}.tsv').open('a', encoding='utf-8') as stream:
            stream.write('\t'.join(values) + '\n')

    def see(self, name, subject='', match='', last='2026-06-10', listed='Yes'):
        self.add('focus', 'list', name, subject, match, listed, '2026-06-01', last, '')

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
        self.see('Runtz', 'runtz', 'Same name', '2026-06-02', 'No')
        self.see('Grape Canyon Zkittlez', 'zkittlez', 'Descendant')
        self.see('Mystery')
        content = Content(self.open())
        self.assertEqual(content.marked, {'gelato'})
        self.assertEqual(self.open().mark_label(), 'Star: grown here, June 2026')

    def test_unknown_plants_are_refused(self):
        self.see('Made Up', 'made_up', 'Same name')
        with self.assertRaisesRegex(SystemExit, "unknown IDs \\['made_up'\\]"):
            Content(self.open())

    def test_status_lists_overdue_sites_and_unmatched_names(self):
        self.see('Mystery')
        self.see('Purple Punch', 'purple_punch', 'Same name')
        self.assertNotIn('https://example.com', '\n'.join(facilities.report(self.open(), Content(), date(2026, 7, 9))))
        lines = '\n'.join(facilities.report(self.open(), Content(), date(2026, 7, 10)))
        self.assertIn('Menu due for another look, last read 2026-06-10: https://example.com', lines)
        self.assertIn('Not in our records (1): Mystery', lines)

    def finish(self):
        """Leave the files a real build would, without drawing."""
        def build(staged):
            staged.poster.mkdir()
            for name in (facilities.pdf(staged).name, facilities.pdf(staged).with_suffix('.svg').name, 'preview.png'):
                (staged.poster / name).write_text('good', encoding='utf-8')
            return 'a' * 64
        def fit(staged):
            (staged.data / 'placement.json').write_text(json.dumps({'added': []}), encoding='utf-8')
            return staged
        base = Content()
        with patch.object(facilities, 'build', build), patch.object(facilities, 'fit', fit):
            return facilities.rebuild(self.open(), base, facilities.shared_digest(base))

    def problem(self):
        with patch('builtins.print') as shown:
            try:
                facilities.check(['test-farm'])
            except SystemExit:
                return shown.call_args_list[0].args[0]
        return ''

    def test_check_catches_a_poster_that_was_not_rebuilt(self):
        self.assertIn('no usable manifest', self.problem())
        self.finish()
        self.assertEqual(self.problem(), '')
        self.see('Gelato', 'gelato', 'Same name')
        self.assertIn('not rebuilt since a change to focus.tsv', self.problem())
        self.finish()
        (self.directory.parent / 'menu.txt').write_text('Runtz\n', encoding='utf-8')
        self.assertIn('not rebuilt since a change to menu.txt', self.problem())
        self.finish()
        with patch.object(facilities, 'shared_digest', lambda _: 'new'):
            self.assertIn('shared data and code', self.problem())
        with patch.object(Content, 'contested_descent', lambda _: {('a', 'b')}):
            self.assertIn('placed again', self.problem())
        with patch.object(facilities, 'FITTER', ('fit_facility.py',)):
            self.assertIn('placed again', self.problem())

    def test_check_catches_missing_and_changed_files(self):
        facility = self.finish()
        for name in ('cannabis-through-time-test-farm.pdf', 'cannabis-through-time-test-farm.svg', 'preview.png', 'report.txt'):
            path = facility.poster / name
            good = path.read_bytes()
            path.write_text('altered', encoding='utf-8')
            self.assertIn(name, self.problem())
            path.unlink()
            self.assertIn(name, self.problem())
            path.write_bytes(good)
        self.assertEqual(self.problem(), '')

    def test_a_failed_drawing_keeps_the_last_good_poster(self):
        facility = self.finish()
        before = {path: path.read_bytes() for path in facility.directory.rglob('*') if path.is_file()}
        def fit(staged):
            (staged.data / 'layout.tsv').write_text('half done', encoding='utf-8')
            return staged
        def build(staged):
            staged.poster.mkdir(exist_ok=True)
            facilities.pdf(staged).write_text('bad', encoding='utf-8')
            raise SystemExit('the audit failed')
        with patch.object(facilities, 'fit', fit), patch.object(facilities, 'build', build), patch('builtins.print'), \
                self.assertRaisesRegex(SystemExit, 'the audit failed'):
            facilities.rebuild(self.open(), Content(), '')
        self.assertEqual({path: path.read_bytes() for path in facility.directory.rglob('*') if path.is_file()}, before)
        self.assertEqual([path.name for path in self.folder.iterdir()], ['test-farm'])

    def write_menu(self, *names, when=1782000000):  # 21 June 2026, after the first list was read.
        menu = self.folder / 'test-farm' / 'menu.txt'
        menu.write_text('\n'.join(names) + '\n', encoding='utf-8')
        os.utime(menu, (when, when))
        with patch('builtins.print') as self.said:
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

    def test_two_lists_on_one_day(self):
        self.assertEqual(self.write_menu('Blue Dream').marked(), {'blue_dream'})
        facility = self.write_menu('Gushers')
        self.assertEqual(facility.marked(), {'gushers'})
        self.assertEqual(len(facility.focus), 2)

    def test_only_the_word_none_clears_a_list(self):
        self.write_menu('Blue Dream')
        self.assertEqual(self.write_menu('# nothing yet').marked(), {'blue_dream'})
        self.assertIn('Write none', self.said.call_args.args[0])
        (self.folder / 'test-farm' / 'menu.txt').unlink()
        self.assertEqual(facilities.read_menu(self.open(), Content()).marked(), {'blue_dream'})
        with self.assertRaisesRegex(SystemExit, 'only line'):
            self.write_menu('None', 'Runtz')
        facility = self.write_menu('None', when=1782100000)
        self.assertEqual((facility.current(), len(facility.focus)), ([], 1))
        self.assertEqual(facility.sites['list']['checked_on'], date.fromtimestamp(1782100000).isoformat())

    def test_no_match_lasts(self):
        self.see('Blue Dream', '', 'No match')
        facility = self.write_menu('Blue Dream', 'Runtz')
        self.assertEqual(facility.marked(), {'runtz'})
        self.assertNotIn('Not in our records', '\n'.join(facilities.report(facility, Content(), date(2026, 6, 22))))

    def test_each_menu_keeps_its_own_list_and_date(self):
        self.add('sites', 'shop', 'https://example.com/shop', 'Flower', '30', '', '')
        with self.assertRaisesRegex(SystemExit, 'several menus'):
            self.write_menu('Runtz')
        with self.assertRaisesRegex(SystemExit, 'not in sites.tsv'):
            self.write_menu('[store] 2026-06-20', 'Runtz')
        with self.assertRaisesRegex(SystemExit, 'future'):
            self.write_menu('[shop] 2999-01-01', 'Runtz')
        self.write_menu('[list] 2026-06-12', 'Gelato', 'Runtz', '[shop] 2026-06-15', 'Runtz')
        facility = self.write_menu('[list] 2026-06-12', 'Gelato', 'Runtz', '[shop] 2026-06-20', 'none')
        self.assertEqual({(row['site'], row['name']) for row in facility.current()}, {('list', 'Gelato'), ('list', 'Runtz')})
        self.assertEqual([row['checked_on'] for row in facility.sites.values()], ['2026-06-12', '2026-06-20'])

    def test_a_changed_list_is_dated_automatically(self):
        self.add('sites', 'shop', 'https://example.com/shop', 'Flower', '30', '', '')
        saved = [date.fromtimestamp(when).isoformat() for when in (1782000000, 1782200000, 1782400000)]
        dates = lambda facility: [row['checked_on'] for row in facility.sites.values()]
        self.assertEqual(dates(self.write_menu('[list]', 'Gelato', '[shop]', 'Runtz')), [saved[0], saved[0]])
        facility = self.write_menu('[list]', 'Gelato', '[shop]', 'Gushers', when=1782200000)
        self.assertEqual(dates(facility), [saved[0], saved[1]])  # Only the list that changed.
        self.assertIn('[list] 2026-08-30', '\n'.join(facilities.report(facility, Content(), date(2026, 8, 30))))
        facility = self.write_menu(f'[list] {saved[1]}', 'Gelato', '[shop]', 'Gushers', when=1782400000)
        self.assertEqual(dates(facility), [saved[1], saved[1]])  # Read again and the same.
        facility = self.write_menu('[list]', 'Runtz', '[shop]', 'Gushers', when=1782400000)
        self.assertEqual(dates(facility), [saved[2], saved[1]])

    def test_an_older_menu_file_does_not_turn_back_the_date(self):
        self.see('Gelato', 'gelato', 'Same name')
        facility = self.write_menu('Gelato', when=1700000000)
        self.assertEqual({row['last_seen'] for row in facility.current()}, {'2026-06-10'})

    def test_an_older_list_cannot_replace_a_newer_one(self):
        self.write_menu('[list] 2026-06-12', 'Blue Dream')
        before = (self.directory / 'focus.tsv').read_bytes(), self.sites.read_bytes()
        for names, when in ((('[list] 2026-06-11', 'Gushers'), 1782000000), (('[list] 2026-06-11', 'none'), 1782000000),
                            (('Gushers',), 1700000000)):
            with self.assertRaisesRegex(SystemExit, 'a newer one was read on 2026-06-12'):
                self.write_menu(*names, when=when)
            self.assertEqual(((self.directory / 'focus.tsv').read_bytes(), self.sites.read_bytes()), before)
        facility = self.write_menu('[list] 2026-06-12', 'Gushers')  # A correction on the same day.
        self.assertEqual((facility.marked(), facility.sites['list']['checked_on']), ({'gushers'}, '2026-06-12'))

    def test_a_decision_stays_with_its_menu(self):
        self.add('sites', 'shop', 'https://example.com/shop', 'Flower', '30', '', '')
        self.see('Blue Dream', '', 'No match')
        self.see('House Sherb', 'sherbert', 'Same name')
        self.see('Runtz', 'runtz', 'Same name')
        facility = self.write_menu('[shop]', 'Blue Dream', 'House Sherb', 'Runtz')
        self.assertEqual({row['name']: row['match'] for row in facility.focus if row['site'] == 'shop'},
                         {'Blue Dream': '', 'House Sherb': '', 'Runtz': 'Same name'})
        lines = '\n'.join(facilities.report(facility, Content(), date(2026, 6, 22)))
        self.assertIn('Blue Dream on shop: another menu here says No match', lines)
        self.assertIn('House Sherb on shop: another menu here says Same name, Sherbert', lines)
        self.assertNotIn('Not in our records', lines)

    def test_an_older_profile_is_converted_once(self):
        self.see('House Sherb', 'sherbert', 'Same name')
        self.see('Runtz', 'runtz', 'Same name', '2026-06-02', 'No')
        path = self.directory / 'focus.tsv'
        now = path.read_text(encoding='utf-8').replace('\t\n', '\tA note\n')
        place = TABLES['focus'].index('listed')
        path.write_text(''.join('\t'.join(cell for n, cell in enumerate(line.split('\t')) if n != place) + '\n'
                                for line in now.splitlines()), encoding='utf-8')
        with self.assertRaisesRegex(SystemExit, 'make facility NAME=test-farm'):
            self.open()
        with patch('builtins.print') as shown:
            facilities.upgrade('test-farm')
            facilities.upgrade('test-farm')
        self.assertEqual((path.read_text(encoding='utf-8'), shown.call_count), (now, 1))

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
        self.finish()
        calls = []
        def build(staged):
            calls.append('build')
            if calls == ['build']:
                raise SystemExit('no path')
            staged.poster.mkdir()
            return 'b' * 64
        with patch.object(facilities, 'build', build), patch('builtins.print'), \
                patch.object(facilities, 'fit', lambda one: calls.append('fit') or one):
            facilities.rebuild(self.open(), Content(), '')
        self.assertEqual(calls, ['build', 'fit', 'build'])

    def test_one_failure_does_not_stop_the_others_and_an_old_menu_only_warns(self):
        with patch('builtins.print') as shown, patch.object(facilities, 'rebuild', lambda one, *_: one):
            facilities.create('bad', 'Retail', '')
            for damage in (b'field\tvalue\nname\n', b'\xff\xfe', None):  # A short row, an unreadable file and a missing one.
                path = self.folder / 'bad' / 'data' / 'settings.tsv'
                path.unlink() if damage is None else path.write_bytes(damage)
                self.assertEqual(list(facilities.rebuild_all(['bad', 'test-farm'])), ['bad'])
            facilities.follow()  # Only warns, because the main poster is finished.
            facilities.status(['bad', 'test-farm'])
            with patch('sys.argv', ['facilities.py', 'all']), self.assertRaisesRegex(SystemExit, '1 facility'):
                facilities.main()
        said = '\n'.join(str(call.args[0]) for call in shown.call_args_list)
        for words in ('bad: FAILED', 'test-farm: MENU DUE', 'not redrawn: bad', 'CANNOT BE READ'):
            self.assertIn(words, said)

    def test_the_main_check_does_not_read_facilities(self):
        self.assertNotIn('facilit', (ROOT / 'scripts' / 'check_poster.py').read_text(encoding='utf-8'))

    def test_a_disputed_parent_is_not_dropped_to_make_room(self):
        base = Content()
        fitter = object.__new__(fit_facility.Fitter)
        fitter.base, fitter.contested = base, base.contested_descent()
        fitter.wanted, fitter.upstream, fitter.bridges, fitter.value = set(), set(), [], {}
        fitter.content = lambda *_: base
        disputed = {pair for pair in fitter.contested if pair in {(row['source_id'], row['target_id']) for row in base.connectors}}
        self.assertIn(('chemdog', 'og_kush'), disputed)
        self.assertFalse(any(fitter.spare(pair, base) for pair in disputed))
        self.assertTrue(any(fitter.spare((row['source_id'], row['target_id']), base) for row in base.connectors))
        ends = {end for pair in disputed for end in pair}
        offered = [fitter.victims(key, {}, {}) for key in ('mendocino_purps', 'original_glue', 'gmo_cookies') if key in base.entries]
        self.assertTrue(any(offered))
        self.assertFalse(ends & {plant for plants in offered for plant in plants})

    def test_the_report_flags_a_dispute_the_reader_cannot_see(self):
        base = Content()
        self.assertEqual(facilities.hidden_disputes(base, base), [])
        self.add('connectors', 'acapulco_gold', 'haze', 'Drop')
        self.assertIn('REVIEW: disputed parents not shown (1): Acapulco Gold → Haze',
                      '\n'.join(facilities.report(self.open(), base, date(2026, 6, 22))))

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
        with patch('builtins.print') as shown:
            facilities.check(['test-farm'])
        self.assertEqual(shown.call_args.args[0], 'Checked 0 facility posters.')
