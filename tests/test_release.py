"""Exercise the font-free checker against valid but stale working trees."""
from os import environ
from pathlib import Path
from shutil import copytree
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from content import Content, mark
from lineage_audit import check_artwork, svg_groups


class ReleaseCheckTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.checkout = Path(directory.name)
        for name in ('data', 'docs', 'poster', 'scripts', 'src'):
            copytree(ROOT / name, self.checkout / name)
        (self.checkout / 'requirements.txt').write_bytes((ROOT / 'requirements.txt').read_bytes())

    def replace(self, name, before, after):
        path = self.checkout / name
        original = path.read_text(encoding='utf-8')
        self.assertIn(before, original)
        path.write_text(original.replace(before, after, 1), encoding='utf-8')

    def check_release(self):
        return run([sys.executable, 'scripts/check_poster.py'], cwd=self.checkout, capture_output=True, text=True,
                   env=dict(environ, POSTER_FONT_DIR='/no-poster-fonts', POSTER_SIZE=''))

    def assert_rejected(self, problem):
        result = self.check_release()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(problem, result.stderr)

    def test_a_how_to_title_is_refused(self):
        self.replace('data/map-layout.tsv', 'Hemp papermaking described', 'How to make hemp paper')
        self.assert_rejected('hemp_paper_recipe is titled "How to make hemp paper"')

    def test_a_plant_off_the_map_keeps_only_a_note(self):
        self.replace('data/map-layout.tsv', 'biscotti\t\t', 'biscotti\t2\t')
        self.assert_rejected('biscotti is off the map, so its row can hold only a print_note')

    def test_who_must_be_printed_on_the_card(self):
        self.replace('data/map-layout.tsv', 'Gallup poll: 12%', 'Poll: 12%')
        self.assert_rejected('gallup_support records "Gallup" as its who')

    def test_a_who_missing_from_the_drawing_is_caught(self):
        content, groups = Content(), svg_groups(ROOT / 'poster' / 'cannabis-through-time.svg')
        for node in groups['entry-gallup_support'].iter():
            node.text = (node.text or '').replace('Gallup poll', 'Poll')
        with self.assertRaisesRegex(SystemExit, 'gallup_support does not print its who'):
            check_artwork(content, groups)

    def test_cards_without_who_or_where_are_listed(self):
        content = Content()
        self.assertNotIn('gallup_support', content.unanswered()['who'])
        content.layout['gallup_support']['who'] = ''
        content.layout['gallup_support']['print_place'] = ''
        content.entries['gallup_support']['region'] = 'Not stated'
        missing = content.unanswered()
        self.assertIn('gallup_support', missing['who'])
        self.assertIn('gallup_support', missing['where'])
        content.layout['gallup_support'].update(who='-', print_place='-')
        self.assertFalse(any('gallup_support' in keys for keys in content.unanswered().values()))

    def test_layout_edit_stales_artwork(self):
        self.replace('data/map-layout.tsv', 'Hemp and drug types diverge', 'The split')
        self.assert_rejected('Release inputs changed: data/map-layout.tsv')

    def test_caption_edit_stales_artwork(self):
        path = self.checkout / 'data/lineage-rows.tsv'
        rows = path.read_text(encoding='utf-8').splitlines()
        columns = rows[1].split('\t')
        rows[1] = '\t'.join([*columns[:-1], columns[-1] + ' Edited caption.'])
        path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
        self.assert_rejected('Release inputs changed: data/lineage-rows.tsv')

    def test_coverage_edit_stales_artwork(self):
        self.replace('src/poster.py', "COVERAGE = '", "COVERAGE = 'Updated ")
        self.assert_rejected('Release inputs changed: src/poster.py')

    def test_tampered_preview_is_rejected(self):
        with (self.checkout / 'poster/preview.png').open('ab') as preview:
            preview.write(b'changed')
        self.assert_rejected('Release outputs changed: poster/preview.png')

    def test_obsolete_reference_is_rejected(self):
        (self.checkout / 'data/reference/close-up-rows.tsv').touch()
        self.assert_rejected("unexpected ['close-up-rows.tsv']")

    def test_research_only_edit_keeps_artwork_current(self):
        self.replace('data/candidates.tsv', 'Which study tests the camp-follower idea', 'What evidence tests the camp-follower idea')
        result = self.check_release()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_claim_note_edit_keeps_artwork_current(self):
        self.replace('data/claim-variants.tsv', 'Kailua Kid', 'Kailua Kid of Sierra Seed Company')
        result = self.check_release()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_preferred_claim_cannot_leave_an_alternative_open(self):
        self.replace('data/claim-variants.tsv', 'Open\tAlchimia attributes', 'Preferred\tAlchimia attributes')
        self.assert_rejected('a Preferred answer cannot coexist with Open alternatives')

    def test_a_disputed_arrow_has_to_look_disputed(self):
        content = Content()
        drawn = [(row['source_id'], row['target_id']) for row in content.connectors if row['style'] == 'Route']
        names = {kind: next(f'edge-{a}-{b}' for a, b in drawn if mark(content.links[a, b]) == kind) for kind in ('Disputed', 'Reported')}
        names['card'] = next(f'panel-edge/{panel}/{a}/{b}' for panel, a, b in content.panel_links()
                             if mark(content.links[a, b]) == 'Disputed')
        artwork = ROOT / 'poster/cannabis-through-time.svg'
        check_artwork(content, svg_groups(artwork))
        for name in names.values():
            groups = svg_groups(artwork)
            for node in groups[name].iter():
                node.attrib.pop('stroke-dasharray', None)  # Now it looks like a sound pedigree.
            with self.assertRaisesRegex(SystemExit, 'is not drawn as'):
                check_artwork(content, groups)
        groups = svg_groups(artwork)
        for node in groups['head-' + names['Disputed'][5:]].iter():
            if node.get('fill'):
                node.set('fill', node.get('stroke'))
        with self.assertRaisesRegex(SystemExit, 'is not drawn as Disputed'):
            check_artwork(content, groups)
