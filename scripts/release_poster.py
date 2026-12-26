"""Stage the default-size print files and record the exact inputs and outputs."""
from hashlib import sha256
import json
from os import environ
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import DATA, DEFAULT_SIZE, ROOT, STEM, Content, split

import bibliography


ART = ROOT / 'poster'
REFERENCE = DATA / 'reference'
MANIFEST = ART / 'manifest.json'
PRINT_FILES = (f'{STEM}.pdf', f'{STEM}.svg', 'preview.png')
REFERENCE_FILES = frozenset(f'{name}.tsv' for name in (
    'chronology', 'cultivar-roster', 'entry-roster', 'lineage-rows', 'map-entries',
    'map-routes', 'ranked-inputs', 'relationships', 'turning-points',
))


def digest(payload):
    return sha256(payload).hexdigest()


def file_digests(paths):
    return {path.relative_to(ROOT).as_posix(): digest(path.read_bytes()) for path in sorted(paths)}


def input_digests(content):
    # Research leads and source-read metadata can change independently of the artwork.
    excluded = {'candidates.tsv', 'claim-variants.tsv', 'evidence-review.tsv', 'sources.tsv', 'adjacent-topic-review.tsv'}
    tables = (path for path in DATA.glob('*.tsv') if path.name not in excluded)
    code = (ROOT / 'src').glob('*.py')
    digests = file_digests([*tables, *code, ROOT / 'scripts/export_tables.py', ROOT / 'requirements.txt'])
    claims = (content.entries.values(), content.relationships, content.panels.values(),
              content.chemical_types.values(), content.before_chart)
    locators = {key: content.sources[key]['locator'] for rows in claims for row in rows
                for key in split(row['sources'])}
    digests['data/sources.tsv (claim links)'] = digest(json.dumps(locators, sort_keys=True).encode('utf-8'))
    return digests


def output_digests(art=ART, reference=REFERENCE):
    actual = {path.name for path in reference.glob('*.tsv')}
    if actual != REFERENCE_FILES:
        raise ValueError(f'Reference export differs: missing {sorted(REFERENCE_FILES - actual)}, '
                         f'unexpected {sorted(actual - REFERENCE_FILES)}')
    paths = {**{ART / name: art / name for name in PRINT_FILES},
             **{REFERENCE / name: reference / name for name in REFERENCE_FILES}}
    return {dest.relative_to(ROOT).as_posix(): digest(source.read_bytes()) for dest, source in paths.items()}


def release():
    requested = environ.get('POSTER_SIZE')
    if requested and requested != DEFAULT_SIZE:
        raise SystemExit(f'make release uses the default size {DEFAULT_SIZE}. Use make sizes for both proofs.')
    content = Content()
    inputs = input_digests(content)
    build = ROOT / 'build'
    build.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='release-', dir=build) as directory:
        stage = Path(directory)
        env = dict(environ, POSTER_SIZE=DEFAULT_SIZE, POSTER_OUTPUT_DIR=str(stage), POSTER_FACILITY='')
        for script in ('src/poster.py', 'scripts/export_tables.py'):
            result = run([sys.executable, script], cwd=ROOT, env=env)
            if result.returncode:
                raise SystemExit(result.returncode)
        final_content = Content()
        if inputs != input_digests(final_content):
            raise SystemExit('Release inputs changed during the build. Run make release again.')
        outputs = output_digests(stage, stage / 'tables')
        ART.mkdir(exist_ok=True)
        REFERENCE.mkdir(exist_ok=True)
        for name in PRINT_FILES:
            copyfile(stage / name, ART / name)
        for name in sorted(REFERENCE_FILES):
            copyfile(stage / 'tables' / name, REFERENCE / name)
        for old in REFERENCE.glob('*.tsv'):
            if old.name not in REFERENCE_FILES:
                old.unlink()
        bibliography.PAGE.write_text(bibliography.render(final_content), encoding='utf-8')
        manifest = {'size': DEFAULT_SIZE, 'inputs': inputs, 'outputs': outputs}
        MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    release()
    import facilities
    facilities.rebuild_all(facilities.active())
