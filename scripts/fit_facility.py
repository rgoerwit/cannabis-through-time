"""Choose a place and arrows for the plants one facility works with, then write its layout.tsv and connectors.tsv.

It starts from the main poster and changes as little as it can. docs/facilities.md explains the rules.
Drawing decides whether an arrangement works, so this needs the poster fonts.
"""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from content import Content, UNLISTED, named_plants
from facility import TABLES, open_facility
from map_routing import NoPath
from market_scores import scoreboard

LANE = 'Breeding'
TRIES = 8        # Places to try for one plant before making room.
MOST_DROPS = 2   # Arrows one new plant may push off the map.
MOST_EVICTIONS = 3
AT_ONCE = 4      # Places tried side by side. The result is the same as trying them in order.

helper = None


def start_helper(name):
    global helper
    helper = Fitter(open_facility(name))


def try_place(layout, arrows):
    """Return (arrows, lost, problem, final). Final means no other place would help."""
    before = helper.tests
    try:
        return (*helper.attempt(layout, arrows), '', False, helper.tests-before)
    except helper.poster.TooLong as problem:
        return None, None, f'{problem}. Shorten it in data/.', True, helper.tests-before
    except SystemExit as problem:
        return None, None, str(problem), False, helper.tests-before


class Fitter:
    def __init__(self, facility):
        import poster  # Loads the fonts and the main poster, so only when needed.
        self.poster, self.facility = poster, facility
        self.base = Content()
        facility.check_subjects(self.base)
        self.earlier = dict(facility.layout)
        self.include = {key for key, row in facility.choices.items() if row['choice'] == 'Include'}
        self.exclude = {key for key, row in facility.choices.items() if row['choice'] == 'Exclude'}
        self.wanted = (facility.marked() | self.include) - self.exclude
        self.upstream = self.ancestors(self.wanted)
        self.value = {row['id']: max(row['sales'], row['breeding']) for row in scoreboard(self.base)}
        self.columns = defaultdict(set)
        for key in self.base.on_map():
            if self.base.entries[key]['lane'] == LANE:
                self.columns[self.band(key)].add(self.base.layout[key]['x'])
        self.contested = self.base.contested_descent()
        self.unplaced, self.dropped, self.evicted, self.bridges = {}, [], [], []
        self.tests = 0

    def band(self, key):
        return self.base.band_index(int(self.base.entries[key]['year']))

    def ancestors(self, plants):
        found, waiting = set(), list(plants)
        while waiting:
            row = self.base.cultivars.get(waiting.pop())
            for plant, _ in named_plants(row['parents']) + named_plants(row['ancestors']) if row else ():
                if plant != UNLISTED and plant not in found:
                    found.add(plant)
                    waiting.append(plant)
        return found

    def content(self, layout, arrows):
        self.facility.layout = {key: dict(zip(TABLES['layout'], (key, *row))) for key, row in layout.items()}
        self.facility.connectors = [dict(zip(TABLES['connectors'], (*pair, action))) for pair, action in arrows.items()]
        return Content(self.facility)

    def draw(self, layout, arrows):
        """Place, route and letter one arrangement. Any problem stops it."""
        self.tests += 1
        self.poster.arrange(self.content(layout, arrows))
        self.poster.map_entries(self.poster.Artwork())
        self.poster.map_routes()

    def spare(self, pair, content):
        """An arrow may go when both of its plants keep another and no dispute would go with it."""
        if pair in self.contested:
            return False
        count = defaultdict(int)
        for row in content.connectors:
            count[row['source_id']] += 1
            count[row['target_id']] += 1
        return pair[0] != pair[1] and all(count[key] > 1 for key in pair)

    def attempt(self, layout, arrows):
        """Return the arrows that work with this layout, dropping up to MOST_DROPS that have no path."""
        arrows, lost = dict(arrows), []
        while True:
            try:
                self.draw(layout, arrows)
                return arrows, lost
            except NoPath as problem:
                if len(lost) == MOST_DROPS or not self.spare(problem.pair, self.poster.CONTENT):
                    raise
                lost.append(problem.pair)
                if arrows.get(problem.pair) == 'Add':
                    del arrows[problem.pair]
                else:
                    arrows[problem.pair] = 'Drop'

    def relatives(self, key, shown):
        """Descent links between this plant and plants already on the map."""
        return [pair for pair, row in self.base.links.items() if row['type'] == 'Descent' and key in pair
                and (pair[0] if pair[1] == key else pair[1]) in shown]

    def places(self, key, content):
        """Free places for a plant, best first: its earlier place, then rows near its relatives."""
        entry, choice = self.base.entries[key], self.facility.choices.get(key, {})
        if choice.get('slot'):
            return [(choice['slot'], choice['x'])]
        rows = [str(n) for n in range(int(self.base.lanes[entry['lane']]['rows']))]
        shown = content.on_map()
        near = [int(content.layout[other]['slot']) for pair in self.relatives(key, shown) for other in pair
                if other != key and content.entries[other]['lane'] == LANE]
        if entry['lane'] != LANE:
            return [(row, '') for row in rows]
        band = self.band(key)
        used = {(content.layout[other]['slot'], float(content.layout[other]['x'])) for other in shown
                if content.entries[other]['lane'] == LANE and self.band(other) == band}
        free = [(row, x) for x in sorted(self.columns[band], key=float) for row in rows if (row, float(x)) not in used]
        pairs = [pair for pair in self.relatives(key, shown)
                 if all(content.entries[end]['lane'] == LANE and self.band(end) == band for end in pair)]
        parents = [float(content.layout[a]['x']) for a, b in pairs if b == key]
        children = [float(content.layout[b]['x']) for a, b in pairs if a == key]
        # Leave room on the right for children still to come.
        coming = sum(pair[0] == key and pair[1] in self.wanted - shown and self.band(pair[1]) == band for pair in self.base.links)
        before = self.earlier.get(key, {})

        def cost(place):
            row, x = int(place[0]), float(place[1])
            # A parent reads best on the left.
            backwards = 6*(sum(x <= parent for parent in parents)+sum(x >= child for child in children)+bool(coming)*x)
            return place != (before.get('slot'), before.get('x')), sum(abs(row-other) for other in near)+backwards, x, row

        return sorted(free, key=cost)[:TRIES]

    def bridge(self, key, shown, depth=3):
        """The nearest plants that would tie this one to the map, oldest first. None when there are none."""
        if self.base.entries[key]['lane'] != LANE or self.relatives(key, shown):
            return []
        if depth:
            for (source, target), row in self.base.links.items():
                if target == key and row['type'] == 'Descent' and source not in self.exclude and self.base.entries[source]['lane'] == LANE:
                    older = self.bridge(source, shown, depth-1)
                    if older is not None:
                        return [*older, source]
        return None

    def add(self, key, layout, arrows):
        """Try each free place. Take the first that keeps every arrow, or else the one that loses fewest."""
        content = self.content(layout, arrows)
        best, reason = None, 'no free place in its period'
        links = {pair: 'Add' for pair in self.relatives(key, content.on_map())} if self.base.entries[key]['lane'] == LANE else {}
        trials = [{**layout, key: ('Map', *place)} for place in self.places(key, content)]
        for start in range(0, len(trials), AT_ONCE):
            batch = trials[start:start+AT_ONCE]
            for trial, (found, lost, problem, final, tests) in zip(batch, self.pool.map(try_place, batch, [{**arrows, **links}]*len(batch))):
                self.tests += tests
                if final:
                    return None, problem
                if problem:
                    reason = problem
                elif best is None or len(lost) < len(best[2]):
                    best = trial, found, lost
            if best and not best[2]:
                break
        return best, reason

    def victims(self, key, layout, arrows):
        """Plants that could make room in the same period, least valuable first."""
        content = self.content(layout, arrows)
        away = {end for row in content.connectors for end in (row['source_id'], row['target_id'])
                if any(content.entries[row[side]]['lane'] != LANE for side in ('source_id', 'target_id'))}
        disputed = {end for row in content.connectors for end in (row['source_id'], row['target_id'])
                    if (row['source_id'], row['target_id']) in self.contested}
        keep = self.wanted | self.upstream | away | disputed | set(content.turning_points()) | set(self.bridges)
        return sorted((other for other in content.on_map() - keep
                       if content.entries[other]['lane'] == LANE and content.entries[other]['box'] == 'Cultivar'
                       and self.band(other) == self.band(key)), key=lambda other: (self.value.get(other, 0), other))

    def remove(self, key, layout, arrows):
        """Take a plant off, or stop if that leaves a neighbor without an arrow."""
        layout = {**layout, key: ('Off', '', '')}
        arrows = {pair: action for pair, action in arrows.items() if key not in pair}
        self.content(layout, arrows)
        return layout, arrows

    def place(self, key, layout, arrows):
        best, reason = self.add(key, layout, arrows)
        if best is None and 'Shorten it' not in reason and self.base.entries[key]['lane'] == LANE and not self.facility.choices.get(key, {}).get('slot'):
            removed = 0
            for victim in self.victims(key, layout, arrows):
                if removed == MOST_EVICTIONS:
                    break
                try:
                    smaller = self.remove(victim, layout, arrows)
                except SystemExit:
                    continue
                removed += 1
                best, reason = self.add(key, *smaller)
                if best:
                    self.evicted.append(victim)
                    break
        if best is None:
            self.unplaced[key] = reason
            return layout, arrows
        self.dropped += best[2]
        return best[0], best[1]

    def fit(self):
        layout, arrows = {}, {}
        for key in sorted(self.exclude & self.base.on_map()):
            layout, arrows = self.remove(key, layout, arrows)
        waiting = sorted((key for key in self.wanted if key in self.base.entries and key not in self.base.on_map()),
                         key=lambda key: (not self.facility.choices.get(key, {}).get('slot'),  # Fixed positions first.
                                          int(self.base.entries[key]['year']), key))
        for key in waiting:
            shown = self.content(layout, arrows).on_map()
            if key in shown:
                continue
            older = self.bridge(key, shown)
            if older is None:
                self.unplaced[key] = 'relationships.tsv has no parent or descendant that ties it to the map'
                continue
            start, evicted, dropped = (layout, arrows), len(self.evicted), len(self.dropped)
            for plant in [*older, key]:
                layout, arrows = self.place(plant, layout, arrows)
                if plant in self.unplaced:
                    if plant != key:
                        self.unplaced[key] = f'its link {self.name(plant)} has no room'
                        del self.unplaced[plant]
                    layout, arrows = start  # Undo half-built chains.
                    del self.evicted[evicted:], self.dropped[dropped:]
                    break
            else:
                self.bridges += older
            print(f"  {self.name(key)}: {'no room' if key in self.unplaced else 'placed'}", flush=True)
        self.draw(layout, arrows)
        return layout, arrows

    def name(self, key):
        return self.base.entries[key]['title'] if key in self.base.entries else self.base.cultivars[key]['name']


def write(directory, name, rows):
    lines = ['\t'.join(TABLES[name]), *('\t'.join(row) for row in rows)]
    (directory / f'{name}.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def fit(facility):
    started = monotonic()
    fitter = Fitter(facility)
    with ProcessPoolExecutor(AT_ONCE, initializer=start_helper, initargs=(facility.id,)) as fitter.pool:
        layout, arrows = fitter.fit()
    write(facility.data, 'layout', [(key, *row) for key, row in sorted(layout.items())])
    write(facility.data, 'connectors', [(*pair, action) for pair, action in sorted(arrows.items())])
    added = sorted(key for key, row in layout.items() if row[0] == 'Map' and key not in fitter.bridges)
    placement = {'added': added, 'links': fitter.bridges, 'removed': fitter.evicted,
                 'arrows left out': fitter.dropped, 'not placed': fitter.unplaced}
    (facility.data / 'placement.json').write_text(json.dumps(placement, indent=2) + '\n', encoding='utf-8')
    print(f'Fitted {facility.id} in {monotonic()-started:.0f} seconds after {fitter.tests} trial drawings.')
