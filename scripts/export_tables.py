"""Export the reference tables and preview, then verify the PDF and SVG in build/."""
import csv
from collections import Counter
from pathlib import Path
import sys

from pypdf import PdfReader
from pypdfium2 import PdfDocument

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

import poster
from content import PAGE_POINTS, SHEET_LABEL, parse_sequence, score
from lineage_audit import audit, svg_groups


def write_table(directory, name, header, rows):
    with (directory / f'{name}.tsv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.writer(output, delimiter='\t', lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def main():
    content = poster.CONTENT
    svg_path, pdf_path = (poster.OUTPUT / f'{poster.STEM}.{kind}' for kind in ('svg', 'pdf'))
    groups = svg_groups(svg_path)
    result = audit(content, groups)
    title = {key: row['title'] for key, row in content.entries.items()}
    lane = {key: row['printed_name'] for key, row in content.lanes.items()}
    out = poster.OUTPUT / 'tables'
    out.mkdir(exist_ok=True)

    fields = list(next(iter(content.entries.values())))
    write_table(out, 'entry-roster', [*fields, 'printed_lane', 'verdict'],
                ([*row['record'].values(), lane[row['record']['lane']], row['verdict']] for row in result['rows']))
    on_sale, drawn = content.on_sale(), content.drawn_entries()
    write_table(out, 'cultivar-roster',
                [*next(iter(content.cultivars.values())), 'on_poster', 'reason', 'breeder', 'date_label', 'chem_type', 'on_sale'],
                ([*row.values(), 'yes' if key in drawn else 'no',
                  *(content.entries.get(key, {}).get(field, '') for field in ('reason', 'breeder', 'date_label', 'chem_type')),
                  'yes' if key in on_sale else ''] for key, row in content.cultivars.items()))
    write_table(out, 'relationships',
                ['source_id', 'source_title', 'target_id', 'target_title', 'type', 'strength', 'role', 'rank',
                 'contribution', 'status', 'placement', 'evidence_note', 'sources'],
                ([a, title[a], b, title[b], row['type'], row['strength'], row['role'], row['rank'],
                  row['contribution'], row['status'],
                  result['placements'][a, b], row['evidence_note'], row['sources']]
                 for (a, b), row in content.links.items()))
    write_table(out, 'ranked-inputs',
                ['target_id', 'target_title', 'rank', 'source_id', 'source_title', 'type', 'contribution', 'placement'],
                ([row['id'], title[row['id']], rank, source, title[source], link['type'], link['contribution'], where]
                 for row in result['rows'] for rank, source, link, where in row['inputs']))
    write_table(out, 'map-entries', ['id', 'printed_text', 'lane', 'band', 'x', 'y', 'width', 'height', 'box', 'status'],
                ([key, ' / '.join(node.text or '' for node in groups[f'entry-{key}'].iter() if node.tag.endswith('}text')),
                  poster.LANES[k]['printed_name'], content.bands[band]['label'], x, y, w, h,
                  content.entries[key]['box'], content.entries[key]['status']]
                 for key, (x, y, w, h, k, band) in sorted(poster.CARDS.items(),
                                                          key=lambda item: (item[1][4], item[1][0], item[1][1]))))
    write_table(out, 'map-routes', ['source_id', 'target_id', 'style', 'type', 'contribution'],
                ([row['source_id'], row['target_id'], row['style'],
                  content.links[row['source_id'], row['target_id']]['type'],
                  content.links[row['source_id'], row['target_id']]['contribution']] for row in content.connectors))
    write_table(out, 'lineage-rows', ['panel', 'row', 'strand', 'sequence', 'caption'],
                ([f"P{row['panel']}", row['row'], row['strand'],
                  ' → '.join(', '.join(name or poster.print_title(key) for key, name in column)
                             for column in parse_sequence(row['sequence'])), row['caption']]
                 for row in content.panel_rows))
    write_table(out, 'turning-points', ['number', 'id', 'printed_label', 'date_label', 'status'],
                ([number, key, content.layout[key]['turning_point'], content.entries[key]['date_label'],
                  content.entries[key]['status']] for key, number in content.turning_points().items()))
    counts = Counter(card[-1] for card in poster.CARDS.values())
    write_table(out, 'chronology', ['time_band', 'first_year', 'last_year', 'left_pt', 'right_pt', 'entries'],
                ([band['label'], band['first_year'], band['last_year'], poster.BOUNDS[i], poster.BOUNDS[i+1], counts[i]]
                 for i, band in enumerate(content.bands)))
    ranked = sorted(content.candidates.values(), key=lambda row: (-score(row), row['id']))
    write_table(out, 'research-queue', ['score', 'id', 'proposal', 'lane', 'decision', 'question'],
                ([score(row), row['id'], row['proposal'], lane[row['lane']], row['decision'], row['question']]
                 for row in ranked if row['decision'] in {'Queue', 'Verify'}))

    pdf = PdfReader(pdf_path)
    if len(pdf.pages) != 1 or tuple(pdf.pages[0].mediabox) != (0, 0, *PAGE_POINTS):
        raise SystemExit(f'The PDF must be one {SHEET_LABEL} page.')
    with PdfDocument(pdf_path) as rendered:
        rendered[0].render(scale=2304/PAGE_POINTS[0]).to_pil().save(poster.OUTPUT / 'preview.png')
    drafts = content.drafts()
    print(f"{len(result['rows'])} entries, {len(content.links)} relationships. Verified {SHEET_LABEL} PDF.")
    print(f"Drafts to resolve before a print edition: {', '.join(drafts) or 'none'}")
    for row in result['rows']:
        if row['verdict'].startswith('Marked'):
            print(f"Review {row['id']}: {row['verdict']}")


if __name__ == '__main__':
    main()
