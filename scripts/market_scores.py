"""Score which roster plants sell and which ones breeders build on, then compare the result with the poster.

docs/market-scoring.md explains the rules and their limits. Uses only the standard library.
"""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import Content, RANKED_SIGNALS, SALE_SIGNALS, UNLISTED, current, named_plants

NATIONAL = {'US', 'US and Canada'}
SHELF_CAP = 2  # Most points from store menus, and separately from seed catalogs.
HIGH = 3
GROUPS = {(True, True): 'Sells and breeds', (False, True): 'Mostly breeds',
          (True, False): 'Mostly sells', (False, False): 'Neither'}


def scored(market):
    """Current survey rows for flower and its products."""
    return [row for row in current(market) if row['form'] != 'Hemp seed']


def sales_scores(market):
    """One publisher gives at most 3 points, however many lists it prints."""
    national, places, shelves = defaultdict(int), defaultdict(set), defaultdict(set)
    for row in scored(market):
        plant, source = row['cultivar_id'], row['source']
        if row['match'] != 'Same name' or row['signal'] not in SALE_SIGNALS:
            continue
        if row['signal'] not in RANKED_SIGNALS:
            shelves[plant, row['signal']].add(source)
        elif row['market'] in NATIONAL:
            national[plant, source] = max(national[plant, source], 3 if int(row['rank']) <= 3 else 2)
        else:
            places[plant, source].add(row['market'])
    totals = defaultdict(int)
    for key in set(national) | set(places):
        count = len(places.get(key, ()))
        local = 3 if count >= 4 else 2 if count >= 2 else count
        totals[key[0]] += max(national.get(key, 0), local)
    for (plant, _), sources in shelves.items():
        totals[plant] += min(len(sources), SHELF_CAP)
    return dict(totals)


def breeding_scores(cultivars, market):
    """A plant in the survey gives 1 point to each parent and half to each older ancestor.

    Credit is halved once if any step on the way back is disputed.
    """
    parents, surveyed = {}, set()
    for key, row in cultivars.items():
        disputed = row['pedigree_basis'] == 'Disputed'
        parents[key] = [(plant, credit, disputed) for field, credit in (('parents', 1), ('ancestors', .5))
                        for plant, _ in named_plants(row[field]) if plant != UNLISTED]
    for row in scored(market):
        if row['match'] == 'Same name':
            surveyed.add(row['cultivar_id'])
        elif row['match'] == 'Descendant':
            listing = f"listing:{row['name'].casefold()}"
            parents[listing] = [(row['cultivar_id'], 1, False)]
            surveyed.add(listing)
    totals = defaultdict(float)
    for plant in surveyed:
        best, waiting = {}, list(parents.get(plant, ()))
        while waiting:
            ancestor, credit, disputed = waiting.pop()
            points = credit/2 if disputed else credit
            if points <= best.get(ancestor, 0):
                continue
            best[ancestor] = points
            waiting += [(older, .5, disputed or doubt) for older, _, doubt in parents.get(ancestor, ())]
        for ancestor, points in best.items():
            totals[ancestor] += points
    return dict(totals)


def scoreboard(content):
    """One row for each plant that scores: id, sales, breeding, group and placement."""
    sales, breeding = sales_scores(content.market), breeding_scores(content.cultivars, content.market)
    rows = []
    for key in set(sales) | set(breeding):
        sold, bred = sales.get(key, 0), breeding.get(key, 0)
        entry = content.entries.get(key, {})
        if key not in content.cultivars and entry.get('box') != 'Cannabis':
            continue
        rows.append({'id': key, 'sales': sold, 'breeding': bred, 'group': GROUPS[sold >= HIGH, bred >= HIGH],
                     'landrace': entry.get('box') == 'Cannabis', 'placement': entry.get('placement') or 'Roster only',
                     'reason': entry.get('reason', '')})
    return sorted(rows, key=lambda row: (-max(row['sales'], row['breeding']), -row['sales']-row['breeding'], row['id']))


def main():
    content = Content()
    rows = scoreboard(content)
    name = {key: row['name'] for key, row in content.cultivars.items()}
    name.update({key: row['title'] for key, row in content.entries.items() if key not in name})
    counted = scored(content.market)
    matched = sum(bool(row['cultivar_id']) for row in counted)
    print(f'{matched} of {len(counted)} current survey rows match a roster plant. High means {HIGH} or more points.')
    for group in GROUPS.values():
        chosen = [row for row in rows if row['group'] == group and not row['landrace']]
        if group == 'Neither':
            print(f'\nNeither ({len(chosen)}): ' + ', '.join(sorted(name[row['id']] for row in chosen)))
            continue
        print(f'\n{group}:\n  sales  breeding  plant')
        for row in chosen:
            print(f"  {row['sales']:>5}  {row['breeding']:>8g}  {name[row['id']]:<22} {row['placement']}")
    print('\nLandraces and regional plants, by breeding score only:')
    print('\n'.join(f"  {row['breeding']:>5g}  {name[row['id']]}" for row in rows if row['landrace'] and row['breeding'] >= HIGH))
    print('\nHigh score, not on the map:')
    print('\n'.join(f"  {name[row['id']]:<22} {row['group']:<17} {row['placement']}" for row in rows
                    if row['group'] != 'Neither' and row['placement'] != 'Map') or '  none')
    points = {row['id']: row for row in rows}
    high = {row['id'] for row in rows if row['group'] != 'Neither'}
    print('\nIn the breeding lane as Leading or Ancestor, low on both, and leading to no high scorer:')
    low = [key for key, row in content.entries.items() if row['lane'] == 'Breeding' and row['box'] == 'Cultivar'
           and row['placement'] == 'Map' and not content.descendants(key) & high and row['reason'] in {'Leading', 'Ancestor'} and points.get(key, {}).get('group', 'Neither') == 'Neither']
    print('\n'.join(f"  {name[key]:<22} sales {points.get(key, {}).get('sales', 0)}, breeding {points.get(key, {}).get('breeding', 0):g}"
                    f", {content.entries[key]['reason']}" for key in low) or '  none')


if __name__ == '__main__':
    main()
