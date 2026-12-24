---
name: update-poster
description: Change what appears on the Cannabis Through Time chart, including new entries, removals, wording, dates, lanes, links, lineage cards, turning points and annotated print feedback. Use add-research for unverified material and build-poster to print the current chart.
---

# Update the poster

1. Read [the architecture](../../../docs/architecture.md) and the relevant parts of [the reconstruction guide](../../../docs/reconstruction.md). Apply the [selection steps](../../../docs/architecture.md#decide-what-earns-a-place). For a named plant, work from the shelf survey back to its ancestors.
2. Turn the request into specific proposals. For an addition, say what it explains that nothing nearby does, and whether it belongs on the map, on a lineage card or only in the register. If the claim is unverified, run [add-research](../add-research/SKILL.md) first. For a related organism or compound, record a decision in `data/adjacent-topic-review.tsv`.
3. Check `git status` and the branch. Reuse the branch for the same change, or start one from `main`. Leave unrelated edits alone.
4. Edit the tables in this order. The [step-by-step guide](../../../docs/architecture.md#add-an-entry-step-by-step) shows each row.
   1. `sources.tsv`: the source, if it is new.
   2. `entries.tsv`: the entry. If it came from the queue, keep its ID and mark the candidate `Promoted`.
   3. `cultivars.tsv`: for a named plant, its parents, traits, chemistry and the basis for the pedigree.
   4. `relationships.tsv`: its links, with type and rank. For descent, set the strength and whether the source is a parent or an ancestor.
   5. `map-connectors.tsv` and `map-layout.tsv`: how it looks on the map.
   6. `lineage-rows.tsv`: its strand, if it belongs to one of the nine lineages.
5. Before removing or renaming anything, search for its ID across `data/`.
6. Follow [build-poster](../build-poster/SKILL.md). Look at the changed region, both ends of each changed route, the matching lineage card and the key.
7. Report the evidence, the change, what moved nearby and what is still uncertain. Give the absolute path to the PDF.

If a request would crowd the map, explain what would become harder to read and offer a lineage card, a swap or the 48 × 32 inch sheet. Confirm before changing lanes, time bands, the default sheet size or the chart's basic organization.
