"""Check source tables and the committed print files without rendering fonts."""
import json
import re
from pathlib import Path
import sys

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import (DATA, DEFAULT_SIZE, PAGE_POINTS, REPOSITORY_URL, SHEET_INCHES, SHEET_LABEL, STEM, Content, table,
                     unregistered_background)
from lineage_audit import XLINK, check_artwork, placements, svg_groups

import bibliography
from release_poster import ART, MANIFEST, input_digests, output_digests

STALE = 'Run make release on a feature branch.'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_manifest(content):
    try:
        saved = json.loads(MANIFEST.read_text(encoding='utf-8'))
        current = {'inputs': input_digests(content), 'outputs': output_digests()}
    except (OSError, ValueError) as error:
        raise SystemExit(f'Release manifest or files: {error}. {STALE}') from error
    require(isinstance(saved, dict) and saved.get('size') == DEFAULT_SIZE,
            f'Release manifest has the wrong sheet size. {STALE}')
    for kind, digests in current.items():
        expected = saved.get(kind)
        require(isinstance(expected, dict), f'Release manifest is missing {kind}. {STALE}')
        changed = sorted(path for path in expected.keys() | digests.keys() if expected.get(path) != digests.get(path))
        require(not changed, f'Release {kind} changed: {", ".join(changed)}. {STALE}')


def check_reference(content):
    """The published tables still describe the editable ones."""
    reference = {path.stem: table(path.stem, DATA / 'reference') for path in sorted((DATA / 'reference').glob('*.tsv'))}
    roster = {row['id']: row for row in reference['entry-roster']}
    require(roster.keys() == content.entries.keys(), f'The published roster lists different entries. {STALE}')
    for key, row in content.entries.items():
        require(all(roster[key][field] == value for field, value in row.items()),
                f'{key}: the published roster differs from entries.tsv. {STALE}')
    where = placements(content)
    published = {(row['source_id'], row['target_id']): row for row in reference['relationships']}
    require(published.keys() == content.links.keys(), f'Published relationships differ from the source. {STALE}')
    for pair, row in content.links.items():
        fields = ('type', 'strength', 'role', 'rank', 'contribution', 'status', 'evidence_note', 'sources')
        require(all(published[pair][field] == row[field] for field in fields)
                and published[pair]['placement'] == where[pair],
                f'{pair[0]} → {pair[1]}: the published relationship is out of date. {STALE}')
    require([(row['source_id'], row['target_id'], row['style']) for row in reference['map-routes']] ==
            [(row['source_id'], row['target_id'], row['style']) for row in content.connectors],
            f'Published routes differ from map-connectors.tsv. {STALE}')


def check_print_files(content):
    groups = svg_groups(ART / f'{STEM}.svg')
    check_artwork(content, groups)
    svg = (ART / f'{STEM}.svg').read_text(encoding='utf-8')[:400]
    wide, high = SHEET_INCHES
    require(f'width="{wide}in" height="{high}in"' in svg, f'The checked-in SVG is not {SHEET_LABEL}. {STALE}')
    pdf = PdfReader(ART / f'{STEM}.pdf')
    require(len(pdf.pages) == 1 and tuple(pdf.pages[0].mediabox) == (0, 0, *PAGE_POINTS),
            f'The checked-in PDF must be one {SHEET_LABEL} page. {STALE}')
    page = pdf.pages[0]
    annotations = page.get('/Annots', [])
    require({'version-label', 'print-provenance'} <= groups.keys(), 'The SVG is missing a version label')
    version, footer = groups['version-label'][0].text, groups['print-provenance']
    require(footer[0].text == version and page.extract_text().count(version) == 2,
            'The title and footer must show the same version in the PDF and SVG')
    tag = r'print-\d{4}-\d{2}-\d{2}(?:-r\d+)?'
    printed = re.fullmatch(rf'Print edition ({tag})', version)
    proof = re.fullmatch(rf'Working proof [a-f0-9]{{12}}(?: · Based on ({tag}))?', version)
    require(printed or proof, 'The poster needs a print tag or a working-proof code')
    base = (printed or proof)[1]
    expected = f'{REPOSITORY_URL}/releases/download/{base}/{STEM}.pdf' if base else REPOSITORY_URL
    require(footer[1].get(XLINK) == expected, 'The SVG footer links to the wrong place')
    require(any(item.get_object().get('/A', {}).get('/URI') == expected for item in annotations),
            'The PDF footer must carry the same link as the SVG')
    ref = printed[1] if printed else 'main'
    source_links = {f'{REPOSITORY_URL}/blob/{ref}/{path}'
                    for path in ('data/sources.tsv', 'docs/research-intake.md')}
    require(source_links <= {node.get(XLINK) for node in groups['Sources and scope']},
            'The SVG footer links must match the edition')
    require(source_links <= {item.get_object().get('/A', {}).get('/URI') for item in annotations},
            'The PDF footer links must match the edition')
    if printed:
        require(not content.drafts(), f'A print edition cannot contain drafts: {", ".join(content.drafts())}')
    return version


def main():
    content = Content()
    check_manifest(content)
    check_reference(content)
    version = check_print_files(content)
    require(bibliography.PAGE.is_file() and bibliography.PAGE.read_text(encoding='utf-8') == bibliography.render(content),
            'docs/bibliography.md is out of date. Run make research.')
    print(f'Checked {len(content.entries)} entries, {len(content.links)} relationships, {len(content.sources)} sources '
          f'and the {SHEET_LABEL} PDF and SVG. {version}.')
    waiting = unregistered_background(content.sources)
    if waiting:
        print(f"Note: background files not yet in sources.tsv: {', '.join(waiting)}")


if __name__ == '__main__':
    main()
