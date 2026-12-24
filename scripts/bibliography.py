"""Write docs/bibliography.md from data/sources.tsv, so every address is easy to find again."""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import BACKGROUND_TIER, READ_DIRECTLY, ROOT, Content, split

PAGE = ROOT / 'docs' / 'bibliography.md'
SECTIONS = {
    '1': 'Original studies, laws and official data',
    '2': 'Reviews, books and official summaries',
    '3': 'Journalism, guides and museums',
    '4': 'Seed sellers, breeders, stores and trade press',
}


def render(content):
    """The whole page as text. make check compares it with the saved copy."""
    used = defaultdict(int)
    tables = (content.entries.values(), content.relationships, content.cultivars.values(), content.panels.values(),
              content.chemical_types.values(), content.before_chart)
    for rows in tables:
        for row in rows:
            for source in split(row['sources']):
                used[source] += 1
    for row in content.market:
        used[row['source']] += 1
    lines = ['# Bibliography', '',
             'Every source found so far, with its address and what was read. This page is generated from '
             '[data/sources.tsv](../data/sources.tsv) by `make research`. Edit the table, not this page.', '',
             '"Uses" counts the rows of chart data that cite a source.']
    sources = [(key, row) for key, row in content.sources.items() if row['tier'] != BACKGROUND_TIER]

    def section(title, rows, note=''):
        if not rows:
            return
        lines.extend(['', f'## {title}', ''])
        if note:
            lines.extend([note, ''])
        lines.extend(['| Source | ID | Read | Uses | Notes |', '| --- | --- | --- | --- | --- |'])
        for key, row in sorted(rows, key=lambda item: item[1]['title'].lower()):
            title = row['title'].replace('|', '/')
            read = f"{row['read_extent']}, {row['read_date']}" if row['read_date'] else row['read_extent']
            lines.append(f"| [{title}](<{row['locator']}>) | `{key}` | {read} | {used[key] or ''} | {row['notes'].replace('|', '/')} |")

    for tier, title in SECTIONS.items():
        section(title, [(key, row) for key, row in sources if row['tier'] == tier and row['read_extent'] in READ_DIRECTLY])
    section('Known but not yet read', [(key, row) for key, row in sources if row['read_extent'] not in READ_DIRECTLY],
            'Leads, pages that failed to open, and works known only through someone else. Check the note before trying one again.')
    return '\n'.join(lines) + '\n'


def main():
    PAGE.write_text(render(Content()), encoding='utf-8')


if __name__ == '__main__':
    main()
