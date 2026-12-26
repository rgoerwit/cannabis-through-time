---
name: add-research
description: Register sources, fact-check claims, survey cultivar markets or prioritize research for Cannabis Through Time.
---

# Add research

Work from the repository root. Open the relevant section of the [research intake guide](../../../docs/research-intake.md) for evidence tiers, read extents or candidate scoring. Use the [bibliography](../../../docs/bibliography.md) to find known sources and the [botany guide](../../../docs/botany-guide.md) when assessing a claim about the plant.

Use [search-old-texts](../search-old-texts/SKILL.md) for a survey of historical texts and [score-market](../score-market/SKILL.md) for market rankings or cultivar selection based on sales or breeding influence. Return to the intake steps below when recording findings from either workflow.

- For a read-only review, run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/research_queue.py` to inspect the queue and table diagnostics. Use `make research` after authorized table edits to check the tables and regenerate the tracked bibliography.
- Register sources in `data/sources.tsv` when recording intake. Record the actual tier, `read_extent` and `read_date`. For verification, open the source and check the exact wording, date, place and scope. A search summary supports `Secondary` only. Keep candidate questions and scores in `data/candidates.tsv`, corrections in `data/evidence-review.tsv` and sourced alternatives for an entry or relationship in `data/claim-variants.tsv`.
- For a market survey, append dated observations in `data/market-snapshot.tsv` and add missing names to the cultivar register as needed. Record the strength of each market signal and preserve existing observations.

Report the findings, evidence limits and any records changed. Stop at the research records unless the user requested changes to what readers see. For those changes, follow [update-poster](../update-poster/SKILL.md).
