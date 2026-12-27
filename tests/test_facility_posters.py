"""Follow the README's facility steps in a copy of the project, and draw the posters. Needs the poster fonts."""
from os import environ
from pathlib import Path
import re
from shutil import copytree, ignore_patterns
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from content import LATEST_PDF_URL, Content
from facility import Facility

README = (ROOT / 'README.md').read_text(encoding='utf-8')
STEPS = README.split('## Build a facility- or business-specific version')[1].split('\n## ')[0]
NAME = 'river-road-growers'
FONTS = Path(environ.get('POSTER_FONT_DIR') or '/System/Library/Fonts/Supplemental')


def blocks(kind):
    return [re.sub(r'(?m)^   ', '', text).strip() for text in re.findall(rf'```{kind}\n(.*?)```', STEPS, re.S)]


def printed(path):
    return ' '.join(PdfReader(path).pages[0].extract_text().split())


class ReadmeTests(TestCase):
    def test_every_make_command_in_the_guides_exists(self):
        targets = set(re.findall(r'(?m)^([a-z-]+):', (ROOT / 'Makefile').read_text(encoding='utf-8')))
        for guide in ('README.md', 'docs/facilities.md', '.agents/skills/tailor-poster/SKILL.md'):
            text = (ROOT / guide).read_text(encoding='utf-8')
            named = set(re.findall(r'`make ([a-z][a-z-]*)', text)) | set(re.findall(r'(?m)^ *make ([a-z][a-z-]*)', text))
            self.assertLessEqual(named, targets, guide)

    def test_git_ignores_every_facility_file(self):
        for name in ('menu.txt', 'data/focus.tsv', 'poster/preview.png'):
            self.assertEqual(run(['git', 'check-ignore', '-q', f'facilities/{NAME}/{name}'], cwd=ROOT).returncode, 0, name)
        self.assertEqual(run(['git', 'ls-files', 'facilities'], cwd=ROOT, capture_output=True, text=True).stdout, '')


@skipUnless((FONTS / 'Georgia.ttf').is_file(), 'needs the poster fonts')
class PosterTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.copy = Path(temporary.name).resolve() / 'project'
        copytree(ROOT, self.copy, ignore=ignore_patterns('.git', '.venv', 'build', 'facilities', 'scratch', '__pycache__'))
        self.pdf = self.copy / 'facilities' / NAME / 'poster' / f'cannabis-through-time-{NAME}.pdf'

    def make(self, command):
        env = {key: value for key, value in environ.items() if not key.startswith(('POSTER_', 'MAKE', 'MFLAGS'))}
        env['POSTER_FONT_DIR'] = str(FONTS)
        result = run([*command.split(), f'PYTHON={sys.executable}'], cwd=self.copy, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_the_readme_steps_work_and_the_poster_follows_the_main_one(self):
        start, edit = blocks('sh')
        plants, ending = blocks('text')
        first = self.make(start)
        self.assertIn(edit, first)  # The command tells you the next step, as the README does.
        self.assertIn('no plant names yet', self.make(start))  # Running it too early does no harm.
        menu = self.copy / edit.split()[-1]
        with menu.open('a', encoding='utf-8') as stream:
            stream.write(plants + '\n')
        drawn = self.make(start)
        for line in ending.splitlines():
            self.assertIn(line.strip(), drawn)
        self.assertIn(f'open {self.pdf.relative_to(self.copy)}', drawn)
        text = printed(self.pdf)
        self.assertIn('Gushers', text)
        self.assertIn('Star: stocked here', text)
        self.assertNotIn(NAME, text)
        self.assertIn(f'Main poster · {LATEST_PDF_URL}', text)

        # Correct the spelling, as the output suggests.
        menu.write_text(menu.read_text(encoding='utf-8').replace('Octain', 'Octane'), encoding='utf-8')
        self.assertIn('Starred on the poster (3): Blue Dream, Gushers, Purple Octane', self.make(start))

        # A change to the main poster reaches both posters, with one command.
        cards = self.copy / 'data' / 'entries.tsv'
        old = cards.read_text(encoding='utf-8')
        self.assertIn('\tSeeds uncovered at settlements\t', old)
        cards.write_text(old.replace('\tSeeds uncovered at settlements\t', '\tSeeds at old sites\t'), encoding='utf-8')
        self.make('make')
        for poster in (self.copy / 'build' / 'cannabis-through-time.pdf', self.pdf):
            self.assertIn('Seeds at old sites', printed(poster), poster)
        main = printed(self.copy / 'build' / 'cannabis-through-time.pdf')
        self.assertNotIn('Star: stocked here', main)
        self.assertNotIn(LATEST_PDF_URL, main)

    def test_release_and_check_cover_a_small_grower_poster(self):
        self.make(f'make facility NAME={NAME} KIND=Cultivation')
        folder = self.copy / 'facilities' / NAME
        settings = folder / 'data' / 'settings.tsv'
        settings.write_text(settings.read_text(encoding='utf-8').replace('48x32', '32x24'), encoding='utf-8')
        (folder / 'menu.txt').write_text('Blue Dream\n', encoding='utf-8')
        self.make('make release')
        self.assertNotIn(NAME, self.make('make check'))
        self.assertIn(NAME, self.make('make facility-check'))
        self.assertIn('Star: grown here', printed(self.pdf))
        self.assertEqual([float(side) for side in PdfReader(self.pdf).pages[0].mediabox[2:]], [32 * 72, 24 * 72])

    def test_a_bad_facility_leaves_the_main_poster_alone(self):
        self.make(f'make facility NAME={NAME}')
        (self.copy / 'facilities' / NAME / 'data' / 'settings.tsv').write_text('nonsense\n', encoding='utf-8')
        self.assertIn(f'not redrawn: {NAME}', self.make('make release'))
        self.make('make check')
        for command in ('facility-check', 'facilities'):
            result = run(['make', command, f'PYTHON={sys.executable}'], cwd=self.copy, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, command)

    def crowd(self, size):
        """Alien Cookies has to push an arrow aside, and MAC's parents don't fit on a card."""
        self.make(f'make facility NAME={NAME}')
        folder = self.copy / 'facilities' / NAME
        settings = folder / 'data' / 'settings.tsv'
        settings.write_text(settings.read_text(encoding='utf-8').replace('48x32', size), encoding='utf-8')
        (folder / 'menu.txt').write_text('Alien Cookies\nMAC\n', encoding='utf-8')
        self.make(f'make facility NAME={NAME}')
        report = (folder / 'poster' / 'report.txt').read_text(encoding='utf-8')
        self.assertIn('Added to the map (1): Alien Cookies', report)
        self.assertRegex(report, r'Not drawn: MAC\. Reason: .+')
        self.assertIn('Arrows left out to make room (1): Alien Cookies → Cap Junky', report)
        self.assertNotIn('REVIEW', report)

        main, local = Content(), Content(Facility(folder))
        linked = {end for row in local.connectors for end in (row['source_id'], row['target_id'])}
        self.assertIn('alien_cookies', linked)
        self.assertNotIn('mac', local.on_map())
        disputed = main.contested_descent() & {(row['source_id'], row['target_id']) for row in main.connectors}
        self.assertLessEqual(disputed, local.drawn_links())  # The build itself checks how each line is drawn.

    def test_a_crowded_wall_poster_explains_its_choices(self):
        self.crowd('48x32')

    def test_a_crowded_small_poster_explains_its_choices(self):
        self.crowd('32x24')
