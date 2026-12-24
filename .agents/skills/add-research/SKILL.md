---
name: add-research
description: Take in, check and rank research for Cannabis Through Time. Use when the user adds background files to docs/, shares a paper or link, asks for a fact check or critique, asks what to research next, or wants leads found on a topic. Use update-poster to put something on the chart.
---

# Add research

Run commands from the repository root. The full process and scoring guide is in [docs/research-intake.md](../../../docs/research-intake.md).

1. Run `make research`. It lists background files with no row in `data/sources.tsv`, the ranked candidate queue, draft entries, cited sources nobody has opened, and gaps in the family tree. Check `docs/bibliography.md` before searching for a source.
2. Register each new item in `data/sources.tsv` with an honest tier and `read_extent`. Notes with no reference list, AI summaries and unsourced overviews are tier 5. Leave the original file as the user wrote it.
3. Read the new material against what is already recorded. Pull out claims that could matter to the chart. Use the [botany guide](../../../docs/botany-guide.md) to judge claims about the plant and to spot missing stages. Skip pharmacology and policy detail that would never appear on the chart.
4. Add each new lead to `data/candidates.tsv` with one specific question to answer. Update the row if the lead is already there. Score it 0 to 3 on `explains`, `gap`, `evidence` and `prominence`.
5. For store menus, seed catalogs and sales rankings, add dated rows to `data/market-snapshot.tsv` and any new plant to `data/cultivars.tsv`.
6. Record corrections, conflicts and overstatements in `data/evidence-review.tsv`. Say what each source claims and which one the chart should follow.
7. To verify a claim, find and open the source behind it. Prefer the original study, statute or historical text. Check that it supports the exact wording, date and place. Then update `read_extent`, `read_date` and the claim's `status`.
8. Run `make research` again. It also validates the tables. Report what was registered, the top-ranked leads, corrections found and anything you could not open.

Stop there unless the user asked for a chart change. Ranking decides what to research first. Placement is a separate decision in [update-poster](../update-poster/SKILL.md).
