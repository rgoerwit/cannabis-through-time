---
name: update-poster
description: Edit Cannabis Through Time poster content, dates, placement, links or lineage cards, including changes requested on a marked-up proof.
---

# Update the poster

Check `git status --short --branch` before editing. Reuse the branch for the same work and preserve unrelated edits.

1. **Decide what belongs.** Apply the [inclusion tests](../../../docs/architecture.md#decide-what-earns-a-place) to new material and choose map, lineage card or register. Center policy coverage on changes in cultivation, breeding or use. Use the 1937 act, the 2018 hemp definition and its 2025 amendment as the main US federal landmarks. Include state-market history where it explains changes in the crop. Load [add-research](../add-research/SKILL.md) when a claim needs verification. Record decisions about related organisms or compounds in `data/adjacent-topic-review.tsv`.
2. **Edit the inputs.** Use the [source-to-output map](../../../docs/architecture.md#source-to-output-map) to identify the tables. Carry a promoted candidate's ID into `entries.tsv` and mark the candidate `Promoted`. Search `data/` for references to removed IDs. Use the relevant section of the [reconstruction guide](../../../docs/reconstruction.md) when changing dates, lanes, links or placement. [Write for a reader new to the subject](../../../docs/architecture.md#write-each-card-for-a-stranger). Name who acted or what the source is and explain what changed or what remains disputed. Title each card as a historical event, such as “Hemp papermaking described”, never as advice such as “How to make hemp paper”. On a marked-up proof, clarify ambiguous marks only when they could affect the result.
3. **Check the proof.** Run `make research` after editing tables, then use [build-poster](../build-poster/SKILL.md). Check both sizes after layout changes or changes to uncertainty labels or marks. Inspect changed cards, the key and both ends of affected routes. If a route fails the [clearance checks](../../../docs/architecture.md#source-to-output-map), adjust the placement or use a matching letter and inspect the result. Report changes, remaining uncertainty and the absolute PDF path.

Read the proof as someone who has never seen the tables. Check whether a changed card makes clear when and where it belongs, who acted or what was found, and why it matters. Use a role, community or institution to orient unfamiliar names. Check for context lost to badge, lettered-route or short-text overrides. Follow the affected story across adjacent cards, lanes and periods. Use visible dates and labels for comparison and reserve influence arrows for sourced connections.

If space is tight, keep the detail that best helps readers follow the story. Consider a shorter label, a swap, a lineage card or the register before shrinking type or adding boxes. For chart-wide changes, consult the [design trials in the editorial roadmap](../../../docs/editorial-roadmap.md#time-and-event-design) and use a full-density proof. Confirm changes to lane definitions, time bands, default sheet size or overall organization unless the user already requested them.
