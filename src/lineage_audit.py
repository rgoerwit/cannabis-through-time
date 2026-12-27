"""Compare the registered entries and relationships with the drawn SVG."""
from collections import Counter, defaultdict
from xml.etree import ElementTree

from content import UNLISTED, joining, mark, parse_sequence

def svg_groups(path):
    return {node.attrib['id']: node for node in ElementTree.parse(path).iter() if 'id' in node.attrib}


def expect(condition, message):
    if not condition:
        raise SystemExit(f'Artwork problem: {message}')


def expected_key(content):
    """Every kind of box, badge and line the tables put on the poster."""
    entries = [content.entries[key] for key in content.drawn_entries()]
    columns = [(column, [target for i, target in enumerate(steps[n+1]) if i not in joining(row['sequence'])[n+1]])
               for row in content.panel_rows for steps in [parse_sequence(row['sequence'])]
               for n, column in enumerate(steps[:-1])]
    letters = any(row['style'] != 'Route' for row in content.connectors)
    boxes = {{'Cannabis': 'plain', 'Cultivar': 'cultivar', 'Related': 'related'}[row['box']] for row in entries}
    boxes |= {'lane', 'modern', 'tab'} | ({'letter'} if letters else set())
    boxes |= {'start'} if any(row['highlight'] == 'yes' for row in content.layout.values()) else set()
    boxes |= {'turning'} if content.turning_points() else set()
    boxes |= {'sale'} if (content.on_sale() - content.marked) & content.on_map() else set()
    boxes |= {'focus'} if content.marked & content.drawn_entries() else set()
    boxes |= {'draft'} if content.drafts() else set()
    boxes |= {'unlisted'} if any(source == UNLISTED for column, _ in columns for source, _ in column) else set()
    lines = {mark(content.links[pair]) for pair in content.drawn_links()}
    if any(source == UNLISTED for column, _ in columns for source, _ in column):
        lines.add('Disputed')
    if any(content.is_cross(column, target) for column, following in columns for target, _ in following):
        lines.add('Cross')
    return boxes, lines


def line_look(*groups):
    """The dashes and arrowhead of one drawn line. Color, length and the pale outline behind it don't count."""
    paths = [node for group in groups for node in group.iter() if node.tag.endswith('path')]
    paths = [node for n, node in enumerate(paths) if node.get('d') not in {later.get('d') for later in paths[n+1:]}]
    expect(paths, 'a relationship has no line')
    heads = [('filled' if node.get('fill') == node.get('stroke') else 'open' if node.get('fill') != 'none' else 'none',
              node.get('d').count('L')) for node in paths[1:]]
    return paths[0].get('stroke-dasharray'), heads


def check_line_styles(content, groups):
    """Each arrow looks like the key's sample for its kind of evidence, so a disputed link can't pass for a sound one."""
    key = {kind: line_look(groups[f'key-edge/{kind}']) for kind in expected_key(content)[1] - {'Cross'}}
    drawn = {f"edge-{row['source_id']}-{row['target_id']}": (row['source_id'], row['target_id'])
             for row in content.connectors if row['style'] == 'Route'}
    drawn.update({f'panel-edge/{panel}/{a}/{b}': (a, b) for panel, a, b in content.panel_links()})
    for name, pair in drawn.items():
        head = groups.get('head-' + name[5:]) if name.startswith('edge-') else None
        kind = mark(content.links[pair])
        expect(line_look(*[group for group in (groups[name], head) if group is not None]) == key[kind],
               f'{pair[0]} → {pair[1]} is not drawn as {kind}')


def check_artwork(content, groups):
    """Every mark in the SVG matches a table row, and every drawn row has its mark."""
    drawn_entries = {key[6:] for key in groups if key.startswith('entry-')}
    expect(drawn_entries == content.on_map(), 'map entries differ from entries.tsv')
    routes = {f"edge-{row['source_id']}-{row['target_id']}" for row in content.connectors if row['style'] == 'Route'}
    expect({key for key in groups if key.startswith('edge-')} == routes, 'map routes differ from map-connectors.tsv')
    for entry in content.on_map():
        who = content.layout.get(entry, {}).get('who', '')
        printed = ' '.join(node.text or '' for node in groups[f'entry-{entry}'].iter() if node.tag.endswith('text'))
        expect(who in ('', '-') or who in ' '.join(printed.split()), f'{entry} does not print its who, "{who}"')
    for row in content.connectors:
        if row['style'] == 'Route':
            continue
        a, b = row['source_id'], row['target_id']
        for origin, other in ((a, b), (b, a)):
            expect(any(node.get('data-target') == f'entry-{other}' for node in groups[f'entry-{origin}'].iter()),
                   f'{origin} is missing its matching letter to {other}')
    panel_links = {f'panel-edge/{panel}/{a}/{b}' for panel, a, b in content.panel_links()}
    expect({key for key in groups if key.startswith('panel-edge/')} == panel_links,
           'lineage card lines differ from lineage-rows.tsv')
    expect({key[8:] for key in groups if key.startswith('turning-')} == content.turning_points().keys(),
           'turning points differ from map-layout.tsv')
    expect({key[9:] for key in groups if key.startswith('evidence-')} ==
           {content.entries[key]['evidence_code'] for key in content.on_map()},
           'the evidence letters in the key differ from the cards')
    boxes, lines = expected_key(content)
    for prefix, expected in (('key-box/', boxes), ('key-edge/', lines)):
        printed = {key[len(prefix):] for key in groups if key.startswith(prefix)}
        expect(printed == expected, f'the key and the poster disagree on {sorted(printed ^ expected)}')
    check_line_styles(content, groups)


def placements(content):
    """Where each relationship can be seen."""
    result = defaultdict(list)
    for row in content.connectors:
        pair = row['source_id'], row['target_id']
        result[pair].append('Map route' if row['style'] == 'Route' else f"Map {row['style'].lower()[:-1]}{row['style'][-1]}")
    for panel, a, b in content.panel_links():
        if f'P{panel}' not in result[a, b]:
            result[a, b].append(f'P{panel}')
    return {pair: ' / '.join(result.get(pair, ['Register only'])) for pair in content.links}


def audit(content, groups):
    check_artwork(content, groups)
    where = placements(content)
    inputs = defaultdict(list)
    for pair, row in content.links.items():
        inputs[pair[1]].append((int(row['rank']), pair[0], row, where[pair]))
    linked = {entry for pair in content.links for entry in pair}
    rows, summary = [], Counter()
    for entry, record in content.entries.items():
        ranked = sorted(inputs[entry], key=lambda item: item[0])
        if record['placement'] == 'Register':
            verdict = 'Register only'
        elif entry not in linked:
            verdict = 'No registered link'
        elif not ranked:
            verdict = 'Starting point'
        else:
            verdict = f'Strongest input: {ranked[0][3]}'
        if record['placement'] == 'Card' and entry not in content.drawn_entries() - content.on_map():
            verdict = 'Marked Card but missing from every lineage card'
        summary[record['status']] += 1
        rows.append({'id': entry, 'record': record, 'inputs': ranked, 'verdict': verdict})
    return {'rows': rows, 'summary': summary, 'placements': where}
