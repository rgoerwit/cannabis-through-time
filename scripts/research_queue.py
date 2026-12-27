"""Show what research to do next. Uses only the Python standard library."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from content import READ_DIRECTLY, Content, score, split, unregistered_background


def main():
    content = Content()
    waiting = unregistered_background(content.sources)
    print('Background files to register in data/sources.tsv:')
    print('\n'.join(f'  {name}' for name in waiting) or '  none')

    print('\nCandidates, highest score first (out of 24):')
    open_rows = [row for row in content.candidates.values() if row['decision'] in {'Queue', 'Verify'}]
    for row in sorted(open_rows, key=lambda row: (-score(row), row['id'])):
        print(f"  {score(row):>2}  {row['decision']:<6}  {row['id']:<20} {row['question']}")

    print('\nClaims with open alternatives:')
    disputes = {row['claim_id']: row['question'] for row in content.claim_variants if row['assessment'] == 'Open'}
    print('\n'.join(f'  {key:<24} {question}' for key, question in sorted(disputes.items())) or '  none')
    recorded = {row['subject_id'] for row in content.claim_variants}
    missing = sorted(key for key, row in content.cultivars.items()
                     if key in content.entries and row['pedigree_basis'] == 'Disputed' and key not in recorded)
    print('\nDisputed pedigrees with no sourced alternatives recorded:')
    print('  ' + (', '.join(missing) or 'none'))
    for row in content.claim_variants:
        entry = content.entries.get(row['subject_id'])
        if row['assessment'] == 'Preferred' and row['field'] == 'Date' and entry and row['value'] != entry['date_label']:
            print(f"  Review {row['claim_id']}: preferred {row['value']} differs from chart label {entry['date_label']}.")

    print('\nCards that do not answer (see "Write each card for a stranger" in docs/architecture.md):')
    for question, keys in content.unanswered().items():
        print(f"  {question + '?':<7} {', '.join(keys) or 'none'}")

    print('\nDraft entries that need a source read directly:')
    for key, row in content.entries.items():
        if row['status'] == 'draft':
            print(f"  {key:<20} {row['evidence_note']}")
    cited = {source for row in (*content.entries.values(), *content.relationships) for source in split(row['sources'])}
    unread = sorted(key for key in cited if content.sources[key]['read_extent'] not in READ_DIRECTLY)
    print(f"\nCited sources nobody has opened yet: {', '.join(unread) or 'none'}")

    print('\nSold in two or more surveyed places, not on the chart:')
    print('\n'.join(f'  {count}  {name}' for count, name in content.uncharted_names()) or '  none')
    print('\nParents named by two or more pedigrees, with no entry:')
    print('\n'.join(f"  {count}  {name:<20} {', '.join(keys)}" for count, name, keys in content.missing_ancestors()) or '  none')

    print('\nPoster entries by lane:')
    counts = Counter(row['lane'] for row in content.entries.values() if row['placement'] != 'Register')
    for key, lane in content.lanes.items():
        print(f"  {counts[key]:>2}  {lane['printed_name']}")


if __name__ == '__main__':
    main()
