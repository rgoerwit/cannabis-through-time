---
name: update-poster
description: Edit Cannabis Through Time poster content, dates, placement, links or lineage cards, including changes requested on a marked-up proof.
---

# Update the poster

Check `git status --short --branch` before editing. Reuse the branch for the same work and preserve unrelated edits.

1. Apply the [inclusion tests](../../../docs/architecture.md#decide-what-earns-a-place) for new material. Decide what the addition explains and whether it belongs on the map, on a lineage card or in the register. Use [add-research](../add-research/SKILL.md) when a claim needs verification. Record decisions about related organisms or compounds in `data/adjacent-topic-review.tsv`.
2. Use the [source-to-output map and editing guide](../../../docs/architecture.md#source-to-output-map) to identify the affected tables. Preserve IDs across tables. When promoting a candidate, carry its ID into `entries.tsv` and mark the candidate `Promoted`. Search `data/` for references to IDs you remove. Follow the [reconstruction guide](../../../docs/reconstruction.md) for date labels, lanes, relationship types and placement. Word each card [for a stranger](../../../docs/architecture.md#write-each-card-for-a-stranger).
3. Run `make research` after editing tables, then follow [build-poster](../build-poster/SKILL.md) to generate a proof. Inspect edited regions, both ends of affected routes, related lineage cards and the key. Report what changed, any remaining evidence uncertainty and the absolute PDF path.

If space is tight, consider a lineage card or a swap. Confirm chart-wide changes to lane definitions, time bands, default sheet size or overall organization unless the user already requested them.
