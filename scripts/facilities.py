"""Create, build, check and track the posters made for particular facilities. See docs/facilities.md."""
from argparse import ArgumentParser
from collections import defaultdict
from difflib import get_close_matches
from datetime import date, timedelta
from hashlib import sha256
import json
from os import environ
from pathlib import Path
import re
from shlex import quote
from subprocess import run
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from content import DEFAULT_SIZE, Content, split
from facility import FACILITIES, KINDS, TABLES, Facility, facility_ids, open_facility

SOURCE_DAYS = 180  # How long a reading of a facility plant's sources stays fresh.


def digest(payload):
    return sha256(payload).hexdigest()


def shared_digest(content):
    """One code for everything a facility takes from the main poster."""
    from release_poster import input_digests
    return digest(json.dumps(input_digests(content), sort_keys=True).encode('utf-8'))


def facility_inputs(facility, shared):
    return {'shared data and code': shared,
            **{f'{name}.tsv': digest((facility.data / f'{name}.tsv').read_bytes()) for name in TABLES}}


def active():
    return [facility for facility in map(open_facility, facility_ids()) if facility.about['status'] == 'Active']


def plain(name):
    """A name without case, spaces, punctuation or a leading The, so that Blue Dream matches BLUE-DREAM."""
    return re.sub(r'^the(?=.)', '', re.sub(r'[\W_]', '', name.lower()))


def read_menu(facility, base):
    """Bring menu.txt into focus.tsv. Earlier matches stay. New names are matched only on an exact name."""
    if not facility.menu.is_file():
        return facility
    lines = (line.strip() for line in facility.menu.read_text(encoding='utf-8-sig').splitlines())
    menu = list(dict.fromkeys(' '.join(line.split()) for line in lines if line and not line.startswith('#')))
    if not menu:
        return facility
    seen_on = max([date.fromtimestamp(facility.menu.stat().st_mtime).isoformat(), *(row['checked_on'] for row in facility.sites.values())])
    same_day = {row['checked_on'] for row in facility.sites.values()} == {seen_on}
    if same_day and set(menu) == {row['name'] for row in facility.current()}:
        return facility
    known = defaultdict(set)
    for key, row in base.cultivars.items():
        for name in (row['name'], row['short_name'], *row['other_names'].split(',')):
            if plain(name):
                known[plain(name)].add(key)
    site, focus = next(iter(facility.sites)), {row['name']: row for row in facility.focus}
    for name in menu:
        row = focus.setdefault(name, {'site': site, 'name': name, 'subject_id': '', 'match': '', 'first_seen': seen_on, 'note': ''})
        row['last_seen'] = seen_on
        if not row['subject_id'] and len(known[plain(name)]) == 1:
            row['subject_id'], row['match'] = min(known[plain(name)]), 'Same name'
    save(facility, 'focus', focus.values())
    save(facility, 'sites', ({**row, 'checked_on': seen_on} for row in facility.sites.values()))
    return Facility(facility.directory)


def save(facility, name, rows):
    lines = ['\t'.join(TABLES[name]), *('\t'.join(row[field] for field in TABLES[name]) for row in rows)]
    (facility.data / f'{name}.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def fit(facility):
    """Find places and arrows. This runs apart because the page size is fixed when the drawing code loads."""
    env = dict(environ, POSTER_SIZE=facility.about['size'], POSTER_FACILITY='')
    result = run([sys.executable, __file__, 'fit', facility.id], cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit((result.stderr or result.stdout).strip().splitlines()[-1])
    return Facility(facility.directory)


def build(facility, shared):
    """Draw and verify one poster, and record what went into it."""
    env = dict(environ, POSTER_FACILITY=facility.id, POSTER_SIZE=facility.about['size'], POSTER_OUTPUT_DIR=str(facility.poster))
    printed = ''
    for script in ('src/poster.py', 'scripts/export_tables.py'):
        result = run([sys.executable, script], cwd=ROOT, env=env, capture_output=True, text=True)
        if result.returncode:
            reason = (result.stderr or result.stdout).strip().splitlines() or ['unknown error']
            raise SystemExit(reason[-1])
        printed += result.stdout
    manifest = {'artwork_sha256': re.search(r'Artwork SHA-256: ([a-f0-9]{64})', printed)[1],
                'inputs': facility_inputs(facility, shared)}
    (facility.data / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def request(facility, base):
    """A code for what has to be placed: the marked plants, their relationships and the hand choices."""
    wanted = sorted(facility.marked() & base.entries.keys())
    links = sorted(pair for pair in base.links if set(pair) & set(wanted))
    return digest(json.dumps([wanted, links, sorted(map(sorted, map(dict.items, facility.choices.values())))]).encode('utf-8'))


def rebuild(facility, base, shared):
    """Take in the menu, place its plants if they changed, and draw. Refit if a change to the main poster broke the old plan."""
    facility = read_menu(facility, base)
    placed = facility.data / 'placed.txt'
    asked = request(facility, base)
    fresh = not placed.is_file() or placed.read_text(encoding='utf-8') != asked
    if fresh:
        facility = fit(facility)
    try:
        build(facility, shared)
    except SystemExit as problem:
        if fresh:
            raise
        print(f'{facility.id}: {problem}\n  Finding a new arrangement.')
        facility = fit(facility)
        build(facility, shared)
    placed.write_text(asked, encoding='utf-8')
    return facility


def pdf(facility):
    return facility.poster / f'cannabis-through-time-{facility.id}.pdf'


def rebuild_all(facilities):
    """Redraw each active poster after a change to the main one. One that fails does not stop the others."""
    if not facilities:
        return
    today, base = date.today(), Content()
    shared, due, failed = shared_digest(base), [], []
    for facility in facilities:
        try:
            facility = rebuild(facility, base, shared)
            print(f'{facility.id}: {pdf(facility)}')
            due += [(facility.id, row) for row in facility.overdue(today).values()]
        except SystemExit as problem:
            failed.append(facility.id)
            print(f'{facility.id}: FAILED. {problem}')
    for name, row in due:
        print(f"{name}: MENU DUE. Last read {row['checked_on'] or 'never'}: {row['locator']}")
    if failed:
        raise SystemExit(f'{len(failed)} of {len(facilities)} facility posters were not rebuilt')


def old_sources(facility, base, today):
    """Sources behind the marked plants that were last opened too long ago."""
    keys = {key for plant in facility.marked() for rows in (base.cultivars, base.entries) if plant in rows
            for key in split(rows[plant]['sources'])}
    limit = (today - timedelta(SOURCE_DAYS)).isoformat()
    return sorted(key for key in keys if base.sources[key]['read_date'] < limit)


def check(shared_content):
    """Every active facility still fits the shared tables and was rebuilt after their last change."""
    facilities = active()
    shared = shared_digest(shared_content) if facilities else ''
    for facility in facilities:
        Content(facility)
        try:
            saved = json.loads((facility.data / 'manifest.json').read_text(encoding='utf-8'))['inputs']
        except (OSError, ValueError, KeyError) as error:
            raise SystemExit(f'facility {facility.id}: no usable manifest.json ({error}). Run make facilities.') from error
        inputs = facility_inputs(facility, shared)
        changed = sorted(key for key in inputs.keys() | saved.keys() if inputs.get(key) != saved.get(key))
        if changed:
            raise SystemExit(f"facility {facility.id}: not rebuilt since a change to {', '.join(changed)}. Run make facilities.")
    return facilities


def likely(name, base):
    """Our spelling of a misspelled name. A longer name that only contains one of ours is a different plant."""
    names = {plain(row['name']): row['name'] for row in base.cultivars.values()}
    close = get_close_matches(plain(name), names, 1, 0.9)
    return names[close[0]] if close else ''


def report(facility, base, today):
    """What went on the poster and what to do next, in plain words."""
    title = lambda key: base.entries[key]['title'] if key in base.entries else base.cultivars[key]['name']
    lines, content, now = [], Content(facility), facility.current()
    drawn, marked = content.drawn_entries(), facility.marked()
    show = lambda label, names: lines.append(f"{label} ({len(names)}): {', '.join(sorted(names))}") if names else None
    show('Starred on the poster', [title(key) for key in marked & drawn])
    show('Known, but not drawn because they had no room or no recorded family', [title(key) for key in marked - drawn])
    unmatched = sorted({row['name'] for row in now if not row['subject_id']})
    guesses = {name: likely(name, base) for name in unmatched}
    for name, guess in guesses.items():
        if guess:
            lines.append(f"{name}: did you mean {guess}? If it's the same plant, use our spelling in menu.txt.")
    show('Not in our records', [name for name in unmatched if not guesses[name]])
    excluded = {key for key, row in facility.choices.items() if row['choice'] == 'Exclude'}
    show('Taken off the main poster to make room', [title(key) for key in base.on_map() - content.on_map() - excluded])
    for row in facility.overdue(today).values():
        lines.append(f"Menu due for another look, last read {row['checked_on'] or 'never'}: {row['locator']}")
    show('Plant sources to open again', old_sources(facility, base, today))
    return lines


def status(facilities):
    base = Content()
    for facility in facilities:
        print(f'\n{facility.id}' + (' (paused)' if facility.about['status'] == 'Paused' else ''))
        for line in report(facility, base, date.today()):
            print(f'  {line}')
    if not facilities:
        print('No facility posters yet. Start one with: make facility NAME=river-road-growers')


START = """# Paste the plant names below, one on each line. Then save this file.
# Lines that start with # are ignored.
"""


def create(name, kind, menu):
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name):
        raise SystemExit('Use lowercase words joined by hyphens for NAME, such as river-road-growers.')
    if kind not in KINDS:
        raise SystemExit(f"KIND must be one of {', '.join(KINDS)}")
    directory = FACILITIES / name
    (directory / 'data').mkdir(parents=True)
    rows = {'settings': [('name', name), ('kind', kind), ('status', 'Active'), ('place', ''), ('size', DEFAULT_SIZE),
                         ('subtitle', "How the plants found here came to be")],
            'sites': [('menu', menu or 'List supplied by the facility', 'Plant names', '30', '', '')]}
    for table, header in TABLES.items():
        lines = ['\t'.join(row) for row in (header, *rows.get(table, ()))]
        (directory / 'data' / f'{table}.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (directory / 'menu.txt').write_text(START, encoding='utf-8')
    Facility(directory)
    print(f'Started {name}.')
    add_names(directory / 'menu.txt', name)


def add_names(menu, name):
    print(f"""
Next:
  1. Open the list and paste in the plant names, one on each line:
       open -e {shown(menu)}
  2. Save it, then draw the poster:
       make facility NAME={name}""")


def shown(path):
    """A path that can be pasted after a command."""
    return quote(str(path.relative_to(ROOT) if ROOT in path.parents else path))


def make(name, kind, menu):
    """The one command: start a facility, or bring its poster up to date."""
    if not name:
        raise SystemExit('Name the facility, such as make facility NAME=river-road-growers')
    if name not in facility_ids():
        return create(name, kind or 'Retail', menu)
    base = Content()
    facility = read_menu(open_facility(name), base)
    if not facility.current():
        print(f'{name} has no plant names yet.')
        return add_names(facility.menu, name)
    print('Drawing the poster. This can take a minute.', flush=True)
    facility = rebuild(facility, base, shared_digest(base))
    print('\nYour poster is ready.')
    for line in report(facility, base, date.today()):
        print(f'  {line}')
    print(f'\nLook at it:\n  open {shown(pdf(facility))}')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['make', 'all', 'status', 'fit'])
    parser.add_argument('name', nargs='?', default='')
    parser.add_argument('--kind', default='')
    parser.add_argument('--menu', default='')
    given = parser.parse_args()
    if given.command == 'make':
        make(given.name, given.kind, given.menu)
    elif given.command == 'all':
        rebuild_all(active())
    elif given.command == 'status':
        status([open_facility(name) for name in facility_ids()])
    else:
        import fit_facility
        fit_facility.fit(open_facility(given.name))


if __name__ == '__main__':
    main()
