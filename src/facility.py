"""Load one facility's poster settings: the small tables that choose and arrange shared material.

A facility can pick, place and mark plants. Facts stay in data/, so a facility cannot change one.
See docs/facilities.md. Uses only the standard library.
"""
from datetime import date, timedelta
from os import environ
from pathlib import Path
import re

from content import ROOT, SHEET_SIZES, keyed, require, table

FACILITIES = Path(environ.get('POSTER_FACILITIES_DIR') or ROOT / 'facilities')
# Each kind of facility, with the words its mark gets in the key.
KINDS = {'Retail': 'Stocked here', 'Cultivation': 'Grown here', 'Research': 'Studied here'}
STATUSES = {'Active', 'Paused'}
REQUIRED = ('name', 'kind', 'status', 'size', 'subtitle')
OPTIONAL = ('place', 'mark_label', 'print_tag', 'print_sha256')
TABLES = {
    'settings': ('field', 'value'),
    'sites': ('id', 'locator', 'covers', 'refresh_days', 'checked_on', 'note'),
    'focus': ('site', 'name', 'subject_id', 'match', 'listed', 'first_seen', 'last_seen', 'note'),
    'choices': ('id', 'choice', 'slot', 'x', 'reason'),
    'layout': ('id', 'placement', 'slot', 'x'),
    'connectors': ('source_id', 'target_id', 'action'),
}

OLD_FOCUS = tuple(field for field in TABLES['focus'] if field != 'listed')  # Before December 2026.


def day(value, label):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise SystemExit(f'Data problem: {label}: dates look like 2027-01-31, found "{value}"')


class Facility:
    def __init__(self, directory):
        self.directory, self.id = Path(directory), Path(directory).name
        require(re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', self.id), f'facility {self.id}: use lowercase words joined by hyphens')
        self.data, self.menu, self.poster = self.directory / 'data', self.directory / 'menu.txt', self.directory / 'poster'
        require(self.data.is_dir(), f'facility {self.id}: no folder at {self.data}')
        for name, header in TABLES.items():
            path = self.data / f'{name}.tsv'
            require(path.is_file(), f'facility {self.id}: missing {name}.tsv')
            found = tuple(path.read_text(encoding='utf-8').split('\n', 1)[0].rstrip('\r').split('\t'))
            require(name != 'focus' or found != OLD_FOCUS, f'facility {self.id}: focus.tsv is from an older version. Run make facility NAME={self.id} to convert it.')
            require(found == header, f'facility {self.id}: {name}.tsv needs the columns {", ".join(header)}')
        self.about = {key: row['value'] for key, row in keyed(table('settings', self.data), 'field', self.label('settings')).items()}
        self.sites = keyed(table('sites', self.data), 'id', self.label('sites'))
        self.focus = table('focus', self.data)
        self.choices = keyed(table('choices', self.data), 'id', self.label('choices'))
        self.layout = keyed(table('layout', self.data), 'id', self.label('layout'))
        self.connectors = table('connectors', self.data)
        self._check()

    def label(self, name):
        return f'facility {self.id}, {name}.tsv'

    def _check(self):
        label = self.label('settings')
        unknown = set(self.about) - {*REQUIRED, *OPTIONAL}
        require(not unknown, f'{label}: unknown fields {sorted(unknown)}')
        for field in REQUIRED:
            require(self.about.get(field), f'{label}: needs {field}')
        require(self.about['kind'] in KINDS, f'{label}: kind must be one of {sorted(KINDS)}')
        require(self.about['status'] in STATUSES, f'{label}: status must be one of {sorted(STATUSES)}')
        require(self.about['size'] in SHEET_SIZES, f'{label}: size must be one of {sorted(SHEET_SIZES)}')
        require(bool(self.about.get('print_tag')) == bool(self.about.get('print_sha256')),
                f'{label}: set print_tag and print_sha256 together')
        for key, row in self.sites.items():
            label = f"{self.label('sites')}: {key}"
            require(row['locator'] and row['covers'], f'{label}: needs a locator and what it covers')
            require(row['refresh_days'].isdigit() and int(row['refresh_days']) > 0, f'{label}: refresh_days must be a whole number')
            if row['checked_on']:
                day(row['checked_on'], label)
        seen = set()
        for n, row in enumerate(self.focus, 2):
            label = f"{self.label('focus')}:{n}"
            site = self.sites.get(row['site'])
            require(site, f"{label}: unknown site {row['site']}")
            require(site['checked_on'], f"{label}: site {row['site']} has no checked_on date")
            require(row['name'] and (row['site'], row['name']) not in seen, f'{label}: needs a name used once for each site')
            seen.add((row['site'], row['name']))
            first, last = day(row['first_seen'], label), day(row['last_seen'], label)
            require(first <= last <= day(site['checked_on'], label), f'{label}: dates must run first_seen, last_seen, then the site check')
            require(row['listed'] in {'Yes', 'No'}, f'{label}: listed must be Yes or No')
            require(row['match'] in ({'Same name', 'Descendant'} if row['subject_id'] else {'', 'No match'}),
                    f'{label}: match is Same name or Descendant with a subject_id, or No match without one')
        for key, row in self.choices.items():
            label = f"{self.label('choices')}: {key}"
            require(row['choice'] in {'Include', 'Exclude'} and row['reason'], f'{label}: needs Include or Exclude, and a reason')
            require(row['choice'] == 'Include' or not (row['slot'] or row['x']), f'{label}: only an Include row takes a position')
        for key, row in self.layout.items():
            require(row['placement'] in {'Map', 'Off'}, f"{self.label('layout')}: {key} needs placement Map or Off")
        for row in self.connectors:
            require(row['action'] in {'Add', 'Drop'}, f"{self.label('connectors')}: action must be Add or Drop")

    def check_subjects(self, content):
        """Every plant or topic named here has to exist in the shared tables."""
        for name, keys in (('focus', [row['subject_id'] for row in self.focus if row['subject_id']]),
                           ('choices', self.choices), ('layout', self.layout)):
            known = content.entries.keys() | (content.cultivars.keys() if name == 'focus' else set())
            unknown = sorted(set(keys) - known)
            require(not unknown, f'{self.label(name)}: unknown IDs {unknown}. Add them to data/ first.')

    def overdue(self, today):
        """Sites never read, or last read refresh_days ago or longer."""
        return {key: row for key, row in self.sites.items() if not row['checked_on']
                or date.fromisoformat(row['checked_on']) + timedelta(int(row['refresh_days'])) <= today}

    def current(self):
        """Names on the latest accepted list. Other rows stay as a record of what comes and goes."""
        return [row for row in self.focus if row['listed'] == 'Yes']

    def marked(self):
        """Plants and topics to mark on the poster. A descendant's name does not mark its parent."""
        return {row['subject_id'] for row in self.current() if row['match'] == 'Same name'}

    def mark_label(self):
        """For example, 'Star: grown here, January 2027'."""
        words = self.about.get('mark_label') or KINDS[self.about['kind']]
        dates = sorted(row['last_seen'] for row in self.current() if row['match'] == 'Same name')
        when = f", {date.fromisoformat(dates[-1]).strftime('%B %Y')}" if dates else ''
        return f'Star: {words[:1].lower()}{words[1:]}{when}'


def open_facility(name=None):
    """The facility named by the argument or POSTER_FACILITY, or None for the main poster."""
    name = name or environ.get('POSTER_FACILITY')
    return Facility(FACILITIES / name) if name else None


def facility_ids():
    if not FACILITIES.is_dir():
        return []
    return sorted(path.name for path in FACILITIES.iterdir() if path.is_dir() and not path.name.startswith(('.', '_')))
