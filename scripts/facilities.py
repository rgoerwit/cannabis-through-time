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
from shutil import copy2, copytree
from subprocess import run
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from content import DEFAULT_SIZE, STEM, Content, split, table
from facility import FACILITIES, KINDS, OLD_FOCUS, TABLES, Facility, day, facility_ids, open_facility

SOURCE_DAYS = 180  # How long a reading of a facility plant's sources stays fresh.
FITTER = ('fit_facility.py', 'market_scores.py')  # A change to these can change where plants go.
GENERATED = ('layout.tsv', 'connectors.tsv', 'placement.json', 'manifest.json')  # In data/. The manifest goes last.
HEADING = re.compile(r'\[([^\]]+)\]\s*(.*)')


def digest(payload):
    return sha256(payload).hexdigest()


def shared_digest(content):
    """One code for everything a facility takes from the main poster."""
    from release_poster import input_digests
    return digest(json.dumps(input_digests(content), sort_keys=True).encode('utf-8'))


def facility_inputs(facility, shared):
    menu = facility.menu.read_bytes() if facility.menu.is_file() else b''
    return {'shared data and code': shared, 'menu.txt': digest(menu),
            **{f'{name}.tsv': digest((facility.data / f'{name}.tsv').read_bytes()) for name in TABLES}}


def poster_digests(facility):
    return {path.relative_to(facility.poster).as_posix(): digest(path.read_bytes())
            for path in sorted(facility.poster.rglob('*')) if path.is_file()}


def reason(problem):
    return str(problem) or type(problem).__name__


def each(names, action, prepare=lambda name: None):
    """Run one step for each named facility that isn't paused. Return the problems, so that one never stops the others."""
    failed = {}
    for name in names:
        try:
            prepare(name)
            facility = open_facility(name)
            if facility.about['status'] == 'Active':
                action(facility)
        except (SystemExit, Exception) as problem:  # A damaged table can fail in any way.
            failed[name] = reason(problem)
    return failed


def plain(name):
    """A name without case, spaces, punctuation or a leading The, so that Blue Dream matches BLUE-DREAM."""
    return re.sub(r'^the(?=.)', '', re.sub(r'[\W_]', '', name.lower()))


def upgrade(name):
    """Give a focus.tsv from before the listed column that column. A name was listed if it was seen at its menu's last check."""
    data = FACILITIES / name / 'data'
    if not (data / 'focus.tsv').is_file():
        return
    rows = table('focus', data)
    if (data / 'focus.tsv').read_text(encoding='utf-8').split('\n', 1)[0].rstrip('\r').split('\t') != list(OLD_FOCUS):
        return
    checked = {row['id']: row['checked_on'] for row in table('sites', data)}
    for row in rows:
        row['listed'] = 'Yes' if row['last_seen'] == checked.get(row['site']) else 'No'
    write_table(data / 'focus.tsv', 'focus', rows)
    print(f'{name}: added the listed column to focus.tsv.')


def exact_match(name, known):
    """(subject_id, match) when exactly one plant has this name."""
    found = known[plain(name)]
    return (min(found), 'Same name') if len(found) == 1 else ('', '')


def elsewhere(facility, site, name):
    """What was decided about this name on the facility's other menus. It may be a different plant, so it's only a suggestion."""
    return sorted({(row['subject_id'], row['match']) for row in facility.focus
                   if row['site'] != site and row['name'] == name and row['match']})


def read_lists(facility):
    """Split menu.txt into {site: (names, date typed after its heading)}. With several menus, each list needs a heading."""
    if not facility.menu.is_file():
        return {}
    sites, lists, site = list(facility.sites), {}, None
    if len(sites) == 1:
        site = sites[0]
        lists[site] = [], ''
    for line in facility.menu.read_text(encoding='utf-8-sig').splitlines():
        line = ' '.join(line.split())
        if not line or line.startswith('#'):
            continue
        heading = HEADING.fullmatch(line)
        if heading:
            site, read = heading.groups()
            if site not in facility.sites:
                raise SystemExit(f"menu.txt: [{site}] is not in sites.tsv, which has {', '.join(sites)}")
            if lists.get(site, ([],))[0]:
                raise SystemExit(f'menu.txt: [{site}] appears twice')
            if read and day(read, 'menu.txt') > date.today():
                raise SystemExit(f'menu.txt: [{site}] has a date in the future')
            lists[site] = [], read
        elif site is None:
            raise SystemExit(f'menu.txt: sites.tsv has several menus, so put its ID on a line above each list, such as [{sites[0]}]')
        elif line not in lists[site][0]:
            lists[site][0].append(line)
    for site, (names, _) in lists.items():
        if len(names) > 1 and 'none' in map(str.lower, names):
            raise SystemExit('menu.txt: "none" clears a list, so it has to be the only line in it')
    return lists


def date_read(facility, site, names, typed):
    """When a list was read: the typed date, or else the day menu.txt was saved. An older list can't replace a newer one.

    With several menus, saving the file doesn't show that an unchanged list was read again, so its date stays.
    """
    last = facility.sites[site]['checked_on']
    wanted = set() if names[0].lower() == 'none' else set(names)
    changed = wanted != {row['name'] for row in facility.current() if row['site'] == site}
    when = typed or date.fromtimestamp(facility.menu.stat().st_mtime).isoformat()
    if when < last:
        if changed:
            raise SystemExit(f"menu.txt: this list for {site} is from {when}, but a newer one was read on {last}. "
                             + ('If this one is newer, correct or remove the date after its heading.' if typed else
                                'If this one is newer, save the file again.'))
        return last
    return when if typed or changed or not last or len(facility.sites) == 1 else last


def read_menu(facility, base):
    """Bring menu.txt into focus.tsv. Decisions already made there stay. New names are matched only on an exact name."""
    known = defaultdict(set)
    for key, row in base.cultivars.items():
        for name in (row['name'], row['short_name'], *row['other_names'].split(',')):
            if plain(name):
                known[plain(name)].add(key)
    lists = read_lists(facility)
    focus = {(row['site'], row['name']): dict(row) for row in facility.focus}
    sites = {key: dict(row) for key, row in facility.sites.items()}
    for site, (names, typed) in lists.items():
        if not names:  # A blank list may be a slip, so the last one stands.
            if any(row['site'] == site for row in facility.current()):
                print(f'{facility.id}: no names for {site} in menu.txt, so its last list still stands. Write none there to clear it.')
            continue
        read = date_read(facility, site, names, typed)
        sites[site]['checked_on'] = read
        for key, row in focus.items():
            if key[0] == site:
                row['listed'] = 'No'
        for name in names if names[0].lower() != 'none' else ():
            row = focus.setdefault((site, name), {'site': site, 'name': name, 'subject_id': '', 'match': '', 'first_seen': read, 'note': ''})
            row.update(listed='Yes', last_seen=read)
            exact = exact_match(name, known)
            if not row['match'] and set(elsewhere(facility, site, name)) <= {exact}:  # Leave it open if another menu disagrees.
                row['subject_id'], row['match'] = exact
    if list(focus.values()) != facility.focus or sites != facility.sites:
        save(facility, 'focus', focus.values())
        save(facility, 'sites', sites.values())
        return Facility(facility.directory)
    return facility


def save(facility, name, rows):
    write_table(facility.data / f'{name}.tsv', name, rows)


def write_table(path, name, rows):
    lines = ['\t'.join(TABLES[name]), *('\t'.join(row[field] for field in TABLES[name]) for row in rows)]
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def fit(facility):
    """Find places and arrows. This runs apart because the page size is fixed when the drawing code loads."""
    env = dict(environ, POSTER_SIZE=facility.about['size'], POSTER_FACILITY='', POSTER_FACILITIES_DIR=str(facility.directory.parent))
    result = run([sys.executable, __file__, 'fit', facility.id], cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit((result.stderr or result.stdout).strip().splitlines()[-1])
    return Facility(facility.directory)


def build(facility):
    """Draw one poster, check the finished drawing against the tables, and return its fingerprint."""
    env = dict(environ, POSTER_FACILITY=facility.id, POSTER_SIZE=facility.about['size'],
               POSTER_FACILITIES_DIR=str(facility.directory.parent), POSTER_OUTPUT_DIR=str(facility.poster))
    printed = ''
    for script in ('src/poster.py', 'scripts/export_tables.py'):
        result = run([sys.executable, script], cwd=ROOT, env=env, capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(((result.stderr or result.stdout).strip().splitlines() or ['unknown error'])[-1])
        printed += result.stdout
    return re.search(r'Artwork SHA-256: ([a-f0-9]{64})', printed)[1]


def request(facility, base):
    """A code for what decides the layout: the marked plants, their relationships, open disputes, hand choices and the fitter."""
    wanted = sorted(facility.marked() & base.entries.keys())
    links = sorted(pair for pair in base.links if set(pair) & set(wanted))
    choices = sorted(map(sorted, map(dict.items, facility.choices.values())))
    fitter = [digest((ROOT / 'scripts' / name).read_bytes()) for name in FITTER]
    return digest(json.dumps([wanted, links, choices, sorted(base.contested_descent()), fitter]).encode('utf-8'))


def saved(facility, name):
    """One of the JSON files a build leaves in data/, or nothing."""
    try:
        found = json.loads((facility.data / f'{name}.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def rebuild(facility, base, shared):
    """Place, draw and check in a copy of the folder. The last good poster is replaced only when all of that has worked."""
    with TemporaryDirectory(prefix='.stage-', dir=facility.directory.parent) as directory:
        copy = Path(directory) / facility.id
        copytree(facility.data, copy / 'data')
        if facility.menu.is_file():
            copy2(facility.menu, copy)
        staged, asked = Facility(copy), request(facility, base)
        fresh = saved(staged, 'manifest').get('request') != asked or not saved(staged, 'placement')
        if fresh:
            staged = fit(staged)
        try:
            artwork = build(staged)
        except SystemExit as problem:
            if fresh:
                raise
            print(f'{facility.id}: {problem}\n  Finding a new arrangement.')
            staged = fit(staged)
            artwork = build(staged)
        lines = [f'Built {date.today()}. Artwork {artwork[:12]}.', *report(staged, base, date.today(), full=True)]
        (staged.poster / 'report.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        manifest = {'artwork_sha256': artwork, 'request': asked, 'inputs': facility_inputs(staged, shared),
                    'outputs': poster_digests(staged)}
        (staged.data / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        install(staged, facility)
    return Facility(facility.directory)


def install(staged, facility):
    """Move a finished build into place. If this is interrupted, the old manifest no longer agrees and the check says so."""
    moves = [(path, facility.poster / path.relative_to(staged.poster)) for path in sorted(staged.poster.rglob('*')) if path.is_file()]
    moves += [(staged.data / name, facility.data / name) for name in GENERATED]
    for source, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        source.replace(target)


def pdf(facility):
    return facility.poster / f'{STEM}-{facility.id}.pdf'


def rebuild_all(names):
    """Redraw each active poster. Return the problems by facility. One that fails does not stop the others."""
    if not names:
        return {}
    today, base, due = date.today(), Content(), []
    shared = shared_digest(base)

    def redraw(facility):
        facility = rebuild(read_menu(facility, base), base, shared)
        print(f'{facility.id}: {pdf(facility)}')
        due.extend((facility.id, row) for row in facility.overdue(today).values())

    failed = each(names, redraw, upgrade)
    for name, row in due:
        print(f"{name}: MENU DUE. Last read {row['checked_on'] or 'never'}: {row['locator']}")
    for name, problem in failed.items():
        print(f'{name}: FAILED. {problem}\n  Any earlier poster is still there, but it is out of date.')
    return failed


def follow():
    """Redraw after the main poster. That one is finished, so a problem here is only a warning."""
    try:
        failed = rebuild_all(facility_ids())
    except (SystemExit, Exception) as problem:
        failed = {'facilities': reason(problem)}
        print(f'Facility posters: {reason(problem)}')
    if failed:
        print(f"WARNING: the main poster is done, but these were not redrawn: {', '.join(failed)}. Fix them, then run make facilities.")


def old_sources(facility, base, today):
    """Sources behind the marked plants that were last opened too long ago."""
    keys = {key for plant in facility.marked() for rows in (base.cultivars, base.entries) if plant in rows
            for key in split(rows[plant]['sources'])}
    limit = (today - timedelta(SOURCE_DAYS)).isoformat()
    return sorted(key for key in keys if base.sources[key]['read_date'] < limit)


def verify(facility, base, shared):
    """The finished files are the ones that were checked, and nothing behind them has changed since."""
    Content(facility)
    manifest = saved(facility, 'manifest')
    if not (isinstance(manifest.get('inputs'), dict) and isinstance(manifest.get('outputs'), dict)):
        raise SystemExit('no usable manifest.json. Run make facilities.')
    inputs, outputs = facility_inputs(facility, shared), poster_digests(facility)
    changed = sorted(key for key in inputs.keys() | manifest['inputs'].keys() if inputs.get(key) != manifest['inputs'].get(key))
    if changed:
        raise SystemExit(f"not rebuilt since a change to {', '.join(changed)}. Run make facilities.")
    if manifest.get('request') != request(facility, base):
        raise SystemExit('its plants have to be placed again after a change to disputes or the fitter. Run make facilities.')
    needed = {pdf(facility).name, pdf(facility).with_suffix('.svg').name, 'preview.png', 'report.txt'}
    wrong = sorted(key for key in needed | manifest['outputs'].keys()
                   if key not in outputs or outputs[key] != manifest['outputs'].get(key))
    if wrong:
        raise SystemExit(f"missing or changed since the build: {', '.join(wrong)}. Run make facilities.")


def check(names):
    """Verify every active poster, and stop with a list of the ones that aren't right."""
    base, good = Content(), []
    shared = shared_digest(base)
    failed = each(names, lambda facility: (verify(facility, base, shared), good.append(facility.id)))
    for name, problem in failed.items():
        print(f'{name}: {problem}')
    if failed:
        raise SystemExit(f'{len(failed)} facility posters need attention')
    print(f"Checked {len(good)} facility posters{': ' if good else ''}{', '.join(good)}.")


def likely(name, base):
    """Our spelling of a misspelled name. A longer name that only contains one of ours is a different plant."""
    names = {plain(row['name']): row['name'] for row in base.cultivars.values()}
    close = get_close_matches(plain(name), names, 1, 0.9)
    return names[close[0]] if close else ''


def hidden_disputes(content, base):
    """Disputed parents a reader can't see here, though the plant is drawn. The main poster's own choices don't count."""
    drawn, usual, shown, before = content.drawn_links(), base.drawn_links(), content.on_map(), base.on_map()
    return sorted(pair for pair in base.contested_descent()
                  if pair[1] in shown and pair not in drawn and (pair in usual or pair[1] not in before))


def report(facility, base, today, full=False):
    """What went on the poster and what to do next, in plain words. The full one also explains the layout."""
    title = lambda key: base.entries[key]['title'] if key in base.entries else base.cultivars[key]['name']
    lines, content, now, placement = [], Content(facility), facility.current(), saved(facility, 'placement')
    drawn, marked = content.drawn_entries(), facility.marked()
    show = lambda label, names: lines.append(f"{label} ({len(names)}): {', '.join(sorted(names))}") if names else None
    arrows = lambda pairs: [f'{title(a)} → {title(b)}' for a, b in pairs]
    show('Starred on the poster', [title(key) for key in marked & drawn])
    excluded = {key for key, row in facility.choices.items() if row['choice'] == 'Exclude'}
    included = facility.choices.keys() - excluded
    for key in sorted((marked | included) - drawn, key=title):
        why = ('choices.tsv leaves it out' if key in excluded else 'it has no row in entries.tsv' if key not in base.entries
               else placement.get('not placed', {}).get(key, 'it has not been placed yet').split('. Move a card')[0].rstrip('.'))
        lines.append(f'Not drawn: {title(key)}. Reason: {why}.')
    if full:
        show('Added to the map', [title(key) for key in placement.get('added', ())])
        show('Added to link them to the rest', [title(key) for key in placement.get('links', ())])
    others = {(row['site'], row['name']): elsewhere(facility, row['site'], row['name']) for row in now if not row['match']}
    for (site, name), found in sorted(others.items()):
        if found:
            said = ' or '.join(match if match == 'No match' else f'{match}, {title(key)}' for key, match in found)
            lines.append(f'{name} on {site}: another menu here says {said}. If this is the same plant, copy that in focus.tsv.')
    unmatched = sorted({name for (_, name), found in others.items() if not found})
    guesses = {name: likely(name, base) for name in unmatched}
    for name, guess in guesses.items():
        if guess:
            lines.append(f"{name}: did you mean {guess}? If it's the same plant, use our spelling in menu.txt.")
    show('Not in our records', [name for name in unmatched if not guesses[name]])
    if full:
        show('Marked No match', {row['name'] for row in now if row['match'] == 'No match'})
    show('Taken off the main poster to make room', [title(key) for key in base.on_map() - content.on_map() - excluded])
    show('Taken off by hand', [title(key) for key in excluded & base.on_map()])
    show('Arrows left out to make room', arrows(placement.get('arrows left out', ())))
    show('REVIEW: disputed parents not shown', arrows(hidden_disputes(content, base)))
    for site, row in facility.overdue(today).items():
        hint = f'. If it is the same as before, put the date after its heading: [{site}] {today}' if len(facility.sites) > 1 else ''
        lines.append(f"Menu due for another look, last read {row['checked_on'] or 'never'}: {row['locator']}{hint}")
    show('Plant sources to open again', old_sources(facility, base, today))
    return lines


def status(names):
    base = Content()
    if not names:
        print('No facility posters yet. Start one with: make facility NAME=river-road-growers')
    for name in names:
        try:
            facility = open_facility(name)
            lines = report(facility, base, date.today())
        except (SystemExit, Exception) as problem:
            print(f'\n{name}\n  CANNOT BE READ. {reason(problem)}')
            continue
        print(f'\n{name}' + (' (paused)' if facility.about['status'] == 'Paused' else ''))
        for line in lines:
            print(f'  {line}')


START = """# Paste the plant names below, one on each line. Then save this file.
# Lines that start with # are ignored. To clear a list later, write none.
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
    upgrade(name)
    facility = read_menu(open_facility(name), base)
    if not facility.focus:
        print(f'{name} has no plant names yet.')
        return add_names(facility.menu, name)
    print('Drawing the poster. This can take a minute.', flush=True)
    try:
        facility = rebuild(facility, base, shared_digest(base))
    except SystemExit as problem:
        raise SystemExit(f'{problem}\nThe poster was not redrawn. Any earlier one is still there, but it is out of date.') from problem
    print('\nYour poster is ready.')
    for line in report(facility, base, date.today()):
        print(f'  {line}')
    print(f'\nHow it was laid out:\n  open {shown(facility.poster / "report.txt")}')
    print(f'\nLook at it:\n  open {shown(pdf(facility))}')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['make', 'all', 'follow', 'check', 'status', 'fit'])
    parser.add_argument('name', nargs='?', default='')
    parser.add_argument('--kind', default='')
    parser.add_argument('--menu', default='')
    given = parser.parse_args()
    if given.command == 'make':
        make(given.name, given.kind, given.menu)
    elif given.command == 'all':
        failed = rebuild_all(facility_ids())
        if failed:
            raise SystemExit(f'{len(failed)} facility posters were not redrawn')
    elif given.command == 'follow':
        follow()
    elif given.command == 'check':
        check(facility_ids())
    elif given.command == 'status':
        status(facility_ids())
    else:
        import fit_facility
        fit_facility.fit(open_facility(given.name))


if __name__ == '__main__':
    main()
