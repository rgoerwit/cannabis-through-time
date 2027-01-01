"""Load the editable tables and enforce the rules that connect them.

This module needs only the standard library, so the checker and the research
queue can use it on a machine without the print fonts.
"""
import csv
from collections import defaultdict
from os import environ
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

STEM = 'cannabis-through-time'
TITLE = 'Cannabis Through Time'
REPOSITORY_URL = 'https://github.com/rgoerwit/cannabis-through-time'
LATEST_PDF_URL = f'{REPOSITORY_URL}/releases/latest/download/cannabis-through-time.pdf'  # Facility posters print this.

# The same tables fill either sheet. DEFAULT_SIZE is the one released in poster/.
# Run make SIZE=32x24 for a single build on the smaller one. See docs/reconstruction.md.
DEFAULT_SIZE = '48x32'
SHEET_SIZES = {'32x24': (32, 24), '48x32': (48, 32)}
SIZE = environ.get('POSTER_SIZE') or DEFAULT_SIZE
if SIZE not in SHEET_SIZES:
    raise SystemExit(f"Unknown poster size {SIZE}. Use {' or '.join(SHEET_SIZES)}.")
SHEET_INCHES = SHEET_SIZES[SIZE]
PAGE_POINTS = tuple(side*72 for side in SHEET_INCHES)
SHEET_LABEL = f'{SHEET_INCHES[0]} × {SHEET_INCHES[1]} inch'

PLACEMENTS = {'Map', 'Card', 'Register'}
# Reported means growers or sellers say so. It can be printed, and the poster marks it.
STATUSES = {'verified', 'reported', 'draft'}
BOX_KINDS = {'Cannabis', 'Cultivar', 'Related'}
EVIDENCE_CODES = {'G', 'F', 'C', 'D', 'T', 'R'}
# Proposed links are conjecture. They stay in the register and are never drawn.
DRAWN_TYPES = ('Descent', 'Influence', 'Naming', 'Parallel')
RELATIONSHIP_TYPES = {*DRAWN_TYPES, 'Proposed'}
# How well a line of descent is supported, and which row status may claim it.
STRENGTHS = {'Strong': {'verified', 'draft'}, 'Reported': {'reported', 'draft'}, 'Disputed': {'reported', 'draft'}}
ROLES = {'Parent', 'Ancestor'}
UNLISTED = '?'
READ_EXTENTS = {'Full', 'Partial', 'Abstract', 'Secondary', 'Unread'}
READ_DIRECTLY = {'Full', 'Partial', 'Abstract'}
CITABLE_TIERS = {'1', '2', '3'}
BACKGROUND_TIER = '5'
DECISIONS = {'Queue', 'Verify', 'Promoted', 'Register', 'Reject'}
REVIEW_DECISIONS = {'Lineage', 'Archive'}
PERIOD_ROWS = 3
PERIOD_EDGES = {'Dated', 'Loose'}
CLAIM_FIELDS = {'Date', 'Pedigree', 'Identity', 'Attribution', 'Chemistry', 'Other'}
CLAIM_ASSESSMENTS = {'Open', 'Preferred', 'Set aside'}
# Why a named plant earned its place. See docs/architecture.md, Decide what earns a place.
REASONS = {'Leading', 'Ancestor', 'Trait', 'Use'}
# How the parents are known, and the strength of line each basis can support.
PEDIGREE_BASES = {'Genotype', 'Record', 'Breeder', 'Seller', 'Disputed', 'Unknown'}
BASIS_STRENGTHS = {'Genotype': {'Strong'}, 'Record': {'Strong'}, 'Breeder': {'Reported', 'Disputed'},
                   'Seller': {'Reported', 'Disputed'}, 'Disputed': {'Reported', 'Disputed'}, 'Unknown': set()}
SIGNALS = {'Orders', 'Sales', 'Award', 'Store menu', 'Seed catalog', 'Official list'}
SELLER_SIGNALS = {'Store menu', 'Seed catalog'}
RANKED_SIGNALS = {'Orders', 'Sales'}
SALE_SIGNALS = SELLER_SIGNALS | RANKED_SIGNALS
WINDOW_YEARS = 2  # Older market rows stay on record but show no sale dot and earn no points.
SCORE_WEIGHTS = {'explains': 3, 'gap': 2, 'evidence': 2, 'prominence': 1}
# Documentation that ships with the project. Everything else in docs/ is background.
GUIDES = {'architecture.md', 'background-corrections.md', 'bibliography.md', 'botany-guide.md', 'data-dictionary.md', 'facilities.md', 'editorial-roadmap.md', 'historical-texts.md', 'macos-shell.md', 'market-scoring.md',
          'reconstruction.md', 'research-intake.md'}


def require(condition, message):
    if not condition:
        raise SystemExit(f'Data problem: {message}')


def table(name, directory=DATA):
    """Read one TSV as dictionaries, rejecting ragged rows."""
    path = directory / f'{name}.tsv'
    quoting = csv.QUOTE_MINIMAL if directory == DATA / 'reference' else csv.QUOTE_NONE
    with path.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, delimiter='\t', quoting=quoting)
        header = next(rows, [])
        require(header and all(header) and len(header) == len(set(header)),
                f'{path.name}: invalid or missing header')
        result = []
        for row in rows:
            require(len(row) == len(header),
                    f'{path.name}:{rows.line_num}: expected {len(header)} fields, found {len(row)}')
            result.append(dict(zip(header, row)))
    return result


def keyed(rows, field, label):
    result = {}
    for row in rows:
        require(row[field], f'{label}: missing {field}')
        require(row[field] not in result, f'{label}: duplicate {field} {row[field]}')
        result[row[field]] = row
    return result


def split(value):
    return [part.strip() for part in value.split(',') if part.strip()]


def parse_sequence(value):
    """Turn 'a > b:Label, +c > d' into columns of (id, printed label) pairs.

    A leading + marks a plant that joins at that step, so nothing before it is its parent.
    """
    columns = []
    for column in value.split('>'):
        items = []
        for item in split(column):
            entry, _, label = item.lstrip('+').partition(':')
            items.append((entry.strip(), label.strip()))
        columns.append(items)
    return columns


def joining(value):
    """For each step of a sequence, the positions of plants that join there."""
    return [{i for i, item in enumerate(split(column)) if item.startswith('+')} for column in value.split('>')]


def named_plants(value):
    """Split a parents or ancestors field into (id, printed name). The id is ? for a plant with no row."""
    return [(item, '') if not item.startswith('?:') else (UNLISTED, item[2:]) for item in split(value)]


def mark(link):
    """The printed line for a relationship. Descent is drawn by strength, the rest by type."""
    return link['strength'] if link['type'] == 'Descent' else link['type']


def months(value):
    year, _, month = value.partition('-')
    return int(year)*12 + int(month or 12)


def current(market):
    """Survey rows within the window, counted back from the newest row."""
    newest = max(months(row['observed_on']) for row in market)
    return [row for row in market if newest-months(row['observed_on']) < WINDOW_YEARS*12]


def score(candidate):
    return sum(weight * int(candidate[field]) for field, weight in SCORE_WEIGHTS.items())


def unregistered_background(sources):
    """Files dropped in docs/ that have no row in sources.tsv yet."""
    registered = {row['locator'] for row in sources.values()}
    files = (path for path in (ROOT / 'docs').rglob('*') if path.is_file())
    return sorted(
        str(path.relative_to(ROOT)) for path in files
        if not path.name.startswith('.')
        and not (path.parent == ROOT / 'docs' and path.name in GUIDES)
        and 'internal' not in path.relative_to(ROOT / 'docs').parts
        and str(path.relative_to(ROOT)) not in registered)


class Content:
    """All editable tables, validated as a set. A facility changes which rows are drawn and where."""

    def __init__(self, facility=None):
        self.sources = keyed(table('sources'), 'id', 'sources.tsv')
        self.lanes = keyed(table('lanes'), 'lane_id', 'lanes.tsv')
        self.bands = table('time-bands')
        self.periods = table('periods')
        self.entries = keyed(table('entries'), 'id', 'entries.tsv')
        self.layout = keyed(table('map-layout'), 'id', 'map-layout.tsv')
        self.relationships = table('relationships')
        self.connectors = table('map-connectors')
        self.panels = keyed(table('lineages'), 'panel', 'lineages.tsv')
        self.panel_rows = table('lineage-rows')
        self.chemical_types = keyed(table('chemical-types'), 'id', 'chemical-types.tsv')
        self.before_chart = table('before-chart')
        self.candidates = keyed(table('candidates'), 'id', 'candidates.tsv')
        self.adjacent = keyed(table('adjacent-topic-review'), 'id', 'adjacent-topic-review.tsv')
        self.evidence_review = table('evidence-review')
        self.claim_variants = table('claim-variants')
        self.cultivars = keyed(table('cultivars'), 'id', 'cultivars.tsv')
        self.market = table('market-snapshot')
        self.links = {}
        self.facility, self.marked = facility, set()
        if facility:
            self._apply(facility)
        self._check_sources()
        self._check_types()
        self._check_bands()
        self._check_periods()
        self._check_entries()
        self._check_relationships()
        self._check_connectors()
        self._check_panels()
        self._check_adjacent()
        self._check_candidates()
        self._check_claim_variants()
        self._check_market()
        self._check_cultivars()
        if not facility:  # A facility's own list is reason enough.
            self._check_reasons()

    def _apply(self, facility):
        """Lay a facility's placements and arrows over the shared tables."""
        facility.check_subjects(self)
        on_cards = {entry for row in self.panel_rows for column in parse_sequence(row['sequence']) for entry, _ in column}
        blank = dict.fromkeys(next(iter(self.layout.values())), '')
        for key, row in facility.layout.items():
            on = row['placement'] == 'Map'
            self.entries[key] = {**self.entries[key], 'placement': 'Map' if on else 'Card' if key in on_cards else 'Register'}
            if on:
                self.layout[key] = {**self.layout.get(key, blank), 'id': key, 'slot': row['slot'], 'x': row['x']}
            else:
                require(not self.layout.get(key, blank)['turning_point'], f"{facility.label('layout')}: {key} is a turning point and has to stay")
                self.layout.pop(key, None)
        shown = self.on_map()
        self.connectors = [row for row in self.connectors if {row['source_id'], row['target_id']} <= shown]
        for change in facility.connectors:
            pair = change['source_id'], change['target_id']
            if change['action'] == 'Add':
                self.connectors.append({'source_id': pair[0], 'target_id': pair[1], 'style': 'Route'})
                continue
            kept = [row for row in self.connectors if (row['source_id'], row['target_id']) != pair]
            require(len(kept) < len(self.connectors), f"{facility.label('connectors')}: no arrow {pair[0]} → {pair[1]} to drop")
            self.connectors = kept
        self.marked = facility.marked()

    def _cited(self, row, label):
        ids = split(row['sources'])
        unknown = set(ids) - self.sources.keys()
        require(not unknown, f'{label}: unknown source IDs {sorted(unknown)}')
        return [self.sources[item] for item in ids]

    def _check_status(self, row, label):
        """A verified claim rests on a citable source somebody opened."""
        cited = self._cited(row, label)
        require(row['status'] in STATUSES, f'{label}: status must be one of {sorted(STATUSES)}')
        require(cited, f'{label}: needs at least one source')
        require(all(source['tier'] != BACKGROUND_TIER for source in cited),
                f'{label}: background notes are leads and cannot be cited. Find the source behind them.')
        if row['status'] == 'reported':
            require(any(source['read_extent'] in READ_DIRECTLY for source in cited),
                    f'{label}: reported needs a source read directly, even a seller or grower')
        if row['status'] == 'verified':
            require(any(source['tier'] in CITABLE_TIERS and source['read_extent'] in READ_DIRECTLY
                        for source in cited),
                    f'{label}: verified needs a tier 1–3 source read directly (Full, Partial or Abstract)')

    def _check_sources(self):
        for key, row in self.sources.items():
            require(row['tier'] in CITABLE_TIERS | {'4', BACKGROUND_TIER}, f'source {key}: tier must be 1–5')
            require(row['read_extent'] in READ_EXTENTS, f'source {key}: invalid read_extent')
            require(row['title'] and row['locator'], f'source {key}: needs a title and locator')
            if not row['locator'].startswith('http'):
                require((ROOT / row['locator']).is_file(), f"source {key}: no file at {row['locator']}")

    def _check_claim_variants(self):
        groups = defaultdict(list)
        for n, row in enumerate(self.claim_variants, 2):
            label = f'claim-variants.tsv:{n}'
            subject = row['subject_id']
            require(re.fullmatch(r'[a-z0-9_]+', row['claim_id']), f'{label}: needs a stable claim_id')
            require(subject in self.entries or subject in self.cultivars, f'{label}: unknown subject {subject}')
            require(row['field'] in CLAIM_FIELDS and row['assessment'] in CLAIM_ASSESSMENTS,
                    f'{label}: unknown field or assessment')
            require(all(row[key].strip() for key in ('question', 'value', 'evidence_note')),
                    f'{label}: needs a question, value and evidence note')
            sources = self._cited(row, label)
            require(sources and all(source['tier'] != BACKGROUND_TIER and source['read_extent'] in READ_DIRECTLY
                                    for source in sources), f'{label}: cite sources read directly from tiers 1–4')
            low, high = row['earliest_year'], row['latest_year']
            if low or high:
                require(row['field'] == 'Date' and all(re.fullmatch(r'-?[0-9]+', year)
                                                      for year in (low, high) if year),
                        f'{label}: year bounds must be integers on a Date row')
                require(not (low and high) or int(low) <= int(high), f'{label}: reversed year bounds')
            groups[row['claim_id']].append(row)

        for claim, rows in groups.items():
            label = f'claim {claim}'
            subjects = {(row['subject_id'], row['field'], row['question']) for row in rows}
            values = {row['value'].strip().casefold() for row in rows}
            require(len(subjects) == 1, f'{label}: all alternatives must answer the same question about one subject')
            require(len(rows) >= 2 and len(values) == len(rows), f'{label}: needs at least two distinct alternatives')
            assessments = [row['assessment'] for row in rows]
            require(assessments.count('Preferred') <= 1,
                    f'{label}: at most one alternative can be Preferred')
            require(not {'Open', 'Preferred'} <= set(assessments),
                    f'{label}: a Preferred answer cannot coexist with Open alternatives')
            require(set(assessments) != {'Set aside'}, f'{label}: needs at least one live answer')

    def _check_types(self):
        for key, row in self.chemical_types.items():
            self._check_status(row, f'chemical type {key}')
        for row in self.before_chart:
            self._check_status(row, f"before-chart.tsv: {row['label']}")
        require(self.panels.keys() == set('123456789'), 'lineages.tsv: the page has room for cards 1 to 9')
        for key, row in self.panels.items():
            label = f'lineage card {key}'
            self._check_status(row, label)
            main, also = split(row['main_types']), split(row['also_types'])
            require(main and set(main + also) <= self.main_types() and not set(main) & set(also),
                    f'{label}: main_types and also_types take different types from {sorted(self.main_types())}')

    def main_types(self):
        """Types I to V. A leading + marks a separate trait, not a type."""
        return {key for key in self.chemical_types if not key.startswith('+')}

    def _check_bands(self):
        previous = None
        for band in self.bands:
            first, last = int(band['first_year']), int(band['last_year'])
            require(first <= last, f"time band {band['label']}: years are reversed")
            require(previous is None or first == previous + 1,
                    f"time band {band['label']}: must start the year after the previous band")
            previous = last

    def _check_periods(self):
        """Bars may overlap in time, but two bars in one row may not."""
        spans = defaultdict(list)
        for row in self.periods:
            label = f"period {row['label']}"
            require(row['label'], 'periods.tsv: missing label')
            require(row['row'] in {str(n) for n in range(PERIOD_ROWS)}, f'{label}: row must be 0 to {PERIOD_ROWS-1}')
            require(row['lane'] in self.lanes, f"{label}: unknown lane {row['lane']}")
            require({row['start_edge'], row['end_edge']} <= PERIOD_EDGES, f'{label}: edges must be one of {sorted(PERIOD_EDGES)}')
            try:
                first, last = int(row['first_year']), int(row['last_year'])
            except ValueError:
                raise SystemExit(f'Data problem: {label}: years must be whole numbers, negative for BCE')
            require(first < last, f'{label}: years are reversed')
            self.band_index(first)
            self.band_index(last)
            require(all(last < low or first > high for low, high in spans[row['row']]), f"{label}: overlaps another bar in row {row['row']}")
            spans[row['row']].append((first, last))

    def band_index(self, year):
        for index, band in enumerate(self.bands):
            if int(band['first_year']) <= year <= int(band['last_year']):
                return index
        raise SystemExit(f'Data problem: no time band covers year {year}')

    def _check_entries(self):
        for key, row in self.entries.items():
            label = f'entry {key}'
            require(row['placement'] in PLACEMENTS, f'{label}: invalid placement')
            require(row['lane'] in self.lanes, f"{label}: unknown lane {row['lane']}")
            require(not row['also_lane'] or row['also_lane'] in self.lanes, f'{label}: unknown also_lane')
            require(row['box'] in BOX_KINDS, f'{label}: box must be one of {sorted(BOX_KINDS)}')
            require(row['evidence_code'] in EVIDENCE_CODES, f'{label}: invalid evidence_code')
            require(row['title'] and row['date_label'], f'{label}: needs a title and date_label')
            require((row['evidence_code'] == 'R') == (row['status'] == 'reported') or row['status'] == 'draft',
                    f'{label}: evidence code R and status reported go together')
            require(not row['chem_type'] or row['chem_type'] in self.chemical_types, f'{label}: unknown chem_type')
            require(row['box'] != 'Cultivar' or row['breeder'], f'{label}: name the breeder, or say Unknown or Disputed')
            require(not row['lineage'] or row['lineage'] in self.panels, f'{label}: unknown lineage card')
            require(not row['reason'] or row['reason'] in REASONS, f'{label}: reason must be one of {sorted(REASONS)}')
            require(row['box'] != 'Cultivar' or row['reason'], f'{label}: say why this cultivar earns a place')
            try:
                self.band_index(int(row['year']))
            except ValueError:
                raise SystemExit(f'Data problem: {label}: year must be a whole number, negative for BCE')
            self._check_status(row, label)
        require(self.on_map(), 'the map has no entries')
        for key, row in self.layout.items():
            kept = self.entries.get(key, {})
            if kept.get('placement') == 'Register' and kept['box'] == 'Cultivar':  # Used if a facility poster adds the plant.
                require({name for name, value in row.items() if value} == {'id', 'print_note'},
                        f'map-layout.tsv: {key} is off the map, so its row can hold only a print_note')
                continue
            require(key in self.entries and self.entries[key]['placement'] == 'Map',
                    f'map-layout.tsv: {key} is not a map entry')
            who, entry = self.layout[key]['who'], self.entries[key]
            title = self.layout[key]['print_title'] or entry['title']
            require(not re.match(r'(how|when|where|why|what)\b', title, re.I),
                    f'map-layout.tsv: {key} is titled "{title}". Say what happened, as in "Hemp papermaking described"')
            card = ' '.join((title, self.layout[key]['print_note'] or entry['breeder'],
                             self.printed_place(key)))
            require(who in ('', '-') or who in card, f'map-layout.tsv: {key} records "{who}" as its who, but the card does not print it')

    def printed_place(self, key):
        """Where it happened, for the date line. A dash in map-layout.tsv leaves it off."""
        place = self.layout.get(key, {}).get('print_place') or self.entries[key]['region']
        return '' if place in ('-', 'Not stated', 'International') else place

    def unanswered(self):
        """Map cards outside the breeding lane that leave out where, or who or what source, without a recorded reason."""
        cards = [(key, self.layout.get(key, {})) for key, row in self.entries.items()
                 if row['placement'] == 'Map' and row['lane'] != 'Breeding']
        where = [key for key, layout in cards if not layout.get('print_place') and self.entries[key]['region'] == 'Not stated']
        return {'where': sorted(where), 'who': sorted(key for key, layout in cards if not layout.get('who'))}

    def turning_points(self):
        """Numbered events above the time bands, oldest first."""
        chosen = [key for key, row in self.layout.items() if row['turning_point']]
        chosen.sort(key=lambda key: (int(self.entries[key]['year']), key))
        return {key: number for number, key in enumerate(chosen, 1)}

    def on_map(self):
        return {key for key, row in self.entries.items() if row['placement'] == 'Map'}

    def _check_relationships(self):
        ranks, parents = defaultdict(set), defaultdict(list)
        for row in self.relationships:
            pair = row['source_id'], row['target_id']
            label = f'relationship {pair[0]} → {pair[1]}'
            require(set(pair) <= self.entries.keys() and pair[0] != pair[1], f'{label}: unknown or repeated entry')
            require(pair not in self.links and pair[::-1] not in self.links, f'{label}: already recorded')
            require(row['type'] in RELATIONSHIP_TYPES, f'{label}: invalid type')
            require(row['rank'].isdigit() and row['rank'] not in ranks[pair[1]],
                    f'{label}: rank must be a number used once for each target')
            ranks[pair[1]].add(row['rank'])
            require(row['contribution'] and row['evidence_note'], f'{label}: needs a contribution and evidence_note')
            if row['type'] == 'Descent':
                require(row['strength'] in STRENGTHS and row['role'] in ROLES,
                        f'{label}: descent needs a strength {sorted(STRENGTHS)} and a role {sorted(ROLES)}')
                require(row['status'] in STRENGTHS[row['strength']],
                        f"{label}: {row['strength']} descent cannot have status {row['status']}")
                if row['role'] == 'Parent':
                    require(self.entries[pair[1]]['box'] == 'Cultivar', f'{label}: only a cultivar has parents. Use Ancestor.')
                    parents[pair[1]].append(pair[0])
                    require(len(parents[pair[1]]) <= 2, f'{label}: a cross has two parents. Mark older sources Ancestor.')
            else:
                require(not row['strength'] and not row['role'], f'{label}: strength and role are for descent only')
            if row['type'] != 'Parallel':
                require(int(self.entries[pair[0]]['year']) <= int(self.entries[pair[1]]['year']),
                        f'{label}: the source is later than the target')
            self._check_status(row, label)
            self.links[pair] = row

    def _check_drawn(self, pair, label):
        require(pair in self.links, f'{label}: no matching row in relationships.tsv')
        require(self.links[pair]['type'] in DRAWN_TYPES, f'{label}: proposed links stay in the register')

    def _check_connectors(self):
        seen, letters = set(), set()
        for row in self.connectors:
            pair = row['source_id'], row['target_id']
            label = f'map connector {pair[0]} → {pair[1]}'
            self._check_drawn(pair, label)
            require(set(pair) <= self.on_map(), f'{label}: both ends must be on the map')
            require(pair not in seen, f'{label}: duplicate')
            seen.add(pair)
            style = row['style']
            is_letter = len(style) == 8 and style.startswith('Letter ') and style[-1].isupper()
            require(style == 'Route' or is_letter, f'{label}: style must be "Route" or "Letter A"')
            require(style not in letters, f'{label}: {style} is already used')
            if is_letter:
                letters.add(style)
        joined = {key for pair in seen for key in pair}
        for key in self.on_map():
            row = self.entries[key]
            require(row['lane'] != 'Breeding' or row['box'] != 'Cultivar' or key in joined,
                    f'entry {key}: a cultivar in the breeding lane needs an arrow in map-connectors.tsv. '
                    'Without one, use a lineage card or the register.')

    def panel_links(self):
        """Yield (panel, source, target) for each neighboring pair on a lineage card."""
        for row in self.panel_rows:
            columns = parse_sequence(row['sequence'])
            joins = joining(row['sequence'])
            for n, (left, right) in enumerate(zip(columns, columns[1:])):
                for source, _ in left:
                    for i, (target, _) in enumerate(right):
                        if source != UNLISTED and i not in joins[n+1]:
                            yield row['panel'], source, target

    def is_cross(self, column, target):
        """Two boxes that are the two parents of the next one. An unlisted plant counts as a parent."""
        return len(column) == 2 and all(
            source == UNLISTED or self.links.get((source, target), {}).get('role') == 'Parent' for source, _ in column)

    def contested_descent(self):
        """Descent links that are disputed, or that lead to a plant with competing pedigrees on record."""
        rivals = {row['subject_id'] for row in self.claim_variants if row['field'] == 'Pedigree'}
        return {pair for pair, row in self.links.items()
                if row['type'] == 'Descent' and (row['strength'] == 'Disputed' or pair[1] in rivals)}

    def drawn_links(self):
        pairs = {(row['source_id'], row['target_id']) for row in self.connectors}
        return pairs | {(a, b) for _, a, b in self.panel_links()}

    def drawn_entries(self):
        on_cards = {entry for row in self.panel_rows for column in parse_sequence(row['sequence'])
                    for entry, _ in column if entry != UNLISTED}
        return self.on_map() | on_cards

    def drafts(self):
        """Everything printed that still needs a source. A print edition allows none."""
        rows = [(key, self.entries[key]) for key in self.drawn_entries()]
        rows += [(f'{a} → {b}', self.links[a, b]) for a, b in self.drawn_links()]
        rows += [(f'card {key}', row) for key, row in self.panels.items()]
        rows += [(f'type {key}', row) for key, row in self.chemical_types.items()]
        rows += [(row['label'], row) for row in self.before_chart]
        return sorted(name for name, row in rows if row['status'] == 'draft')

    def _check_panels(self):
        seen, members = set(), defaultdict(set)
        for row in self.panel_rows:
            label = f"lineage card {row['panel']} row {row['row']}"
            require(row['panel'] in self.panels, f'{label}: unknown card')
            require((row['panel'], row['row']) not in seen, f'{label}: duplicate row')
            seen.add((row['panel'], row['row']))
            columns = parse_sequence(row['sequence'])
            for n, column in enumerate(columns):
                require(column, f'{label}: empty step in the sequence')
                for entry, name in column:
                    if entry == UNLISTED:
                        require(name and n + 1 < len(columns), f'{label}: ? needs a printed name and a step after it')
                        continue
                    require(entry in self.entries, f'{label}: unknown entry {entry}')
                    require(self.entries[entry]['placement'] != 'Register',
                            f'{label}: {entry} is kept for the register only')
                    members[row['panel']].add(entry)
        for panel, source, target in self.panel_links():
            self._check_drawn((source, target), f'lineage card {panel}: {source} → {target}')
        for key, row in self.entries.items():
            require(not row['lineage'] or key in members[row['lineage']],
                    f"entry {key}: lineage card {row['lineage']} does not show it")

    def _check_adjacent(self):
        for key, row in self.adjacent.items():
            label = f'adjacent topic {key}'
            self._cited(row, label)
            endpoints = split(row['cannabis_ids'])
            require(row['decision'] in REVIEW_DECISIONS and row['rationale'], f'{label}: needs a decision and rationale')
            if row['decision'] == 'Archive':
                require(self.entries.get(key, {}).get('placement', 'Register') == 'Register',
                        f'{label}: archived topic appears on the poster')
                continue
            require(key in self.entries, f'{label}: not in entries.tsv')
            require(endpoints and all(item in self.entries and self.entries[item]['box'] != 'Related'
                                      for item in endpoints),
                    f'{label}: name at least one cannabis entry it helps explain')
        for key, row in self.entries.items():
            if row['box'] == 'Related' and row['placement'] != 'Register':
                require(self.adjacent.get(key, {}).get('decision') == 'Lineage',
                        f'entry {key}: a related organism or compound needs an approved adjacent-topic review')

    def _check_market(self):
        for n, row in enumerate(self.market, 2):
            label = f'market-snapshot.tsv:{n}'
            self._cited({'sources': row['source']}, label)
            require(row['observed_on'] and row['name'], f'{label}: needs a date and a name')
            require(row['signal'] in SIGNALS, f'{label}: signal must be one of {sorted(SIGNALS)}')
            require(row['signal'] not in RANKED_SIGNALS or (row['market'] and row['rank'].isdigit()),
                    f'{label}: Orders and Sales rows need a market and a rank')
            require(not row['cultivar_id'] or row['cultivar_id'] in self.cultivars, f'{label}: unknown cultivar_id')
            require(row['match'] in ({'Same name', 'Descendant'} if row['cultivar_id'] else {''}),
                    f'{label}: match is Same name or Descendant, and needs a cultivar_id')

    def _check_cultivars(self):
        """The roster and the descent lines must tell the same story."""
        for key, row in self.entries.items():
            require(row['box'] != 'Cultivar' or key in self.cultivars, f'entry {key}: a cultivar needs a row in cultivars.tsv')
        for key, row in self.cultivars.items():
            label = f'cultivar {key}'
            require(self._cited(row, label), f'{label}: needs at least one source')
            require(row['pedigree_basis'] in PEDIGREE_BASES, f'{label}: pedigree_basis must be one of {sorted(PEDIGREE_BASES)}')
            parents, ancestors = named_plants(row['parents']), named_plants(row['ancestors'])
            require(len(parents) <= 2, f'{label}: a cross has two parents. Put older sources in ancestors.')
            require(bool(parents or ancestors) or row['pedigree_basis'] == 'Unknown',
                    f'{label}: with no parents or ancestors, pedigree_basis is Unknown')
            for role, plants in (('Parent', parents), ('Ancestor', ancestors)):
                for plant, _ in plants:
                    if plant == UNLISTED:
                        continue
                    require(plant in self.cultivars or plant in self.entries, f'{label}: unknown plant {plant}. Use ?:Name.')
                    if key not in self.entries or plant not in self.entries:
                        continue
                    link = self.links.get((plant, key), {})
                    require(link.get('role') == role or link.get('status') == 'draft',
                            f'{label}: relationships.tsv does not have {plant} as {role}')
                    require(link['strength'] in BASIS_STRENGTHS[row['pedigree_basis']] or link['status'] == 'draft',
                            f"{label}: a {row['pedigree_basis']} pedigree cannot support a {link['strength']} line")
            named = {plant for plant, _ in parents + ancestors}
            for (source, target), link in self.links.items():
                require(target != key or link['type'] != 'Descent' or source in named,
                        f'{label}: relationships.tsv has {source}, but the roster does not')

    def on_sale(self):
        """Roster plants found under their own name in a recent store, seed catalog or sales ranking."""
        return {row['cultivar_id'] for row in current(self.market)
                if row['match'] == 'Same name' and row['signal'] in SALE_SIGNALS}

    def descendants(self, key):
        """Everything downstream in the roster, however many steps away."""
        children = defaultdict(set)
        for child, row in self.cultivars.items():
            for plant, _ in named_plants(row['parents']) + named_plants(row['ancestors']):
                children[plant].add(child)
        found, waiting = set(), [key]
        while waiting:
            for child in children[waiting.pop()] - found:
                found.add(child)
                waiting.append(child)
        return found

    def _check_reasons(self):
        """Leading and Ancestor can be tested. Trait and Use are judgments, explained in the summary."""
        sellers = defaultdict(set)
        ranked = set()
        for row in self.market:
            if row['match'] != 'Same name':
                continue
            if row['signal'] in RANKED_SIGNALS | {'Award'}:
                ranked.add(row['cultivar_id'])
            elif row['signal'] in SELLER_SIGNALS:
                sellers[row['cultivar_id']].add(row['source'])
        surveyed = {row['cultivar_id'] for row in self.market}
        drawn = self.drawn_entries()
        for key, row in self.entries.items():
            if row['placement'] == 'Register':
                continue
            if row['reason'] == 'Leading':
                require(key in ranked or len(sellers[key]) >= 2,
                        f'entry {key}: Leading needs a sales ranking, a major award, or two stores or catalogs '
                        'with a Same name match in market-snapshot.tsv')
            elif row['reason'] == 'Ancestor':
                below = self.descendants(key)
                require(below & surveyed or len(below & drawn) >= 2,
                        f'entry {key}: Ancestor needs a descendant in market-snapshot.tsv, or two on the poster')

    def uncharted_names(self):
        """Names in two or more survey sources that match no charted plant."""
        seen = defaultdict(set)
        for row in self.market:
            if row['cultivar_id'] not in self.entries:
                seen[row['name']].add(row['source'])
        return sorted(((len(where), name) for name, where in seen.items() if len(where) > 1), reverse=True)

    def missing_ancestors(self):
        """Plants that two or more pedigrees name but the poster lacks."""
        named = defaultdict(set)
        for key, row in self.cultivars.items():
            for plant, name in named_plants(row['parents']) + named_plants(row['ancestors']):
                if plant == UNLISTED and name != 'Unknown':
                    named[name].add(key)
                elif plant != UNLISTED and plant not in self.entries:
                    named[self.cultivars[plant]['name']].add(key)
        return sorted(((len(keys), name, sorted(keys)) for name, keys in named.items() if len(keys) > 1), reverse=True)

    def _check_candidates(self):
        for key, row in self.candidates.items():
            label = f'candidate {key}'
            require(row['decision'] in DECISIONS, f'{label}: invalid decision')
            require(row['lane'] in self.lanes, f'{label}: unknown lane')
            require(all(row[field] in {'0', '1', '2', '3'} for field in SCORE_WEIGHTS),
                    f'{label}: scores run from 0 to 3')
            require(row['question'], f'{label}: say what has to be checked')
            leads = self._cited({'sources': row['lead_sources']}, label)
            require(leads, f'{label}: say where the lead came from')
            require((row['decision'] == 'Promoted') == (key in self.entries),
                    f'{label}: use the same ID in entries.tsv and mark it Promoted, or neither')
