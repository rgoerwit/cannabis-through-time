# Editorial and technical architecture

This is the main guide to what goes on the poster and how a change moves from a table to the print file. The [reconstruction guide](reconstruction.md) covers taxonomy, marks and geometry. The [research guide](research-intake.md) covers finding and checking material. The [data dictionary](data-dictionary.md) defines every field.

## Start from the present and trace backward

A reader arrives knowing something about cannabis today: a store label, a hemp shirt, a CBD bottle, a news story about a law. The poster lets them follow it back. Time reads left to right. Research usually runs the other way, from a familiar present-day feature to the event or lineage that best explains it.

Three stories run together, and the best entries connect them:

- **The plant.** Ancestry, dispersal, domestication, breeding and genetics.
- **The grower.** Fields, landraces, seedless flower, cloning and indoor production.
- **Society.** Fiber, food, ritual, medicine, law and trade.

The plant and the grower come first. The [botany guide](botany-guide.md) lays out the stages from wild plant to present-day crop, with the question each one should answer.

Recent bands get more room per year. Deep time gets one band, because a few well-chosen points carry it. An older entry belongs when it explains something later or gives needed orientation.

## Decide what earns a place

Every addition must meet at least one of these tests, with evidence cited first.

1. **A turning point.** The plant, how it was grown or how people used it was different afterward, across a wide area or a large population. Name the place, period and evidence of scale.
2. **An important connection.** It explains a link that the poster leaves unclear, such as how a botanical name became a store label or how a field practice became an industry.

Fame alone is not enough, and neither is being first, a colorful story or a well-known cultivar name. A cultivar earns a place when later lines descend from it, or when it opened a new kind of plant. Passing a test earns consideration. Print space is limited, so compare the entry with its neighbors and choose:

| Placement | Use it for |
| --- | --- |
| `Map` | A stage most readers need in order to follow the story |
| `Card` | A useful step in one lineage that would crowd the map |
| `Register` | Sound research worth keeping off the poster |

Watch the balance. North America, the last fifty years, THC and law have the most written about them and will fill the chart if nobody intervenes. Look for Asia, Africa, fiber, food and ordinary growers. An honest gap is better than a weak entry.

Before removing something, check which story would become unclear. Record the reason in `evidence-review.tsv` if someone might add it back.

## Weigh evidence

Say what kind of link is known, and no more.

- Similar plants in different places may share ancestry, or people may have selected for the same trait twice.
- A name can travel without the plant, and a plant can travel without its name.
- A custom that resembles an older one may have been invented separately.
- Earlier does not mean ancestral.

Use the [printed line styles](reconstruction.md#links) to keep these apart. Descent has three strengths. Most cultivar pedigrees come from growers and sellers, so they are usually `Reported` or `Disputed`. They can be printed, because the line says how far to trust them. Record a plausible but unproven link as `Proposed`. It stays in the register and cannot be drawn. Give estimates as estimates. When specialists disagree, say so in a few words, as the starter entry on East Asian domestication does.

## Include related organisms and compounds sparingly

Hops, human receptors and synthetic drugs are not cannabis. One can appear if a sourced link makes it a real part of the plant's story, and the decision is recorded in [adjacent-topic-review.tsv](../data/adjacent-topic-review.tsv) with the cannabis entry it helps explain. It gets a dashed blue outline. Pharmacology is the usual temptation. Two or three steps from THC to the body's own system are enough.

## Allocate limited space

Rank the inputs to each entry by how much they explain. Draw the strongest one on the map if a reader can trace it. Use a matching letter at both ends when the line would cross many lanes. Put other useful inputs on a lineage card and leave the rest in the register.

When a request would add many boxes or lines, explain the cost before editing: smaller labels, longer routes and ambiguous crossings. Offer a swap, a lineage card or a register entry. Nine lanes, eight time bands and nine lineage cards fill the page. Changing any of them is a redesign, so agree on it first.

### Two sheet sizes

The poster may be 32 × 24 or 48 × 32 inches. The tables do not change between them. Start on the smaller one. Move up when good entries keep being pushed off the map, when several cells need two cards in a row, or when changed cards are hard to read at print size. Run `make sizes` to compare, and let the user decide. Don't cut worthwhile material only to stay on the smaller sheet.

## Source-to-output map

```text
data/*.tsv  →  src/content.py        loads the tables and checks every rule that joins them
            →  src/poster.py         places cards, finds routes, draws matching PDF and SVG in build/
            →  src/lineage_audit.py  compares the finished SVG with the tables
            →  scripts/export_tables.py   preview and reference tables in build/
            →  make release          copies build/ results to poster/ and data/reference/
            →  make check            verifies those checked-in files without the print fonts
```

The code contains no entries, dates or claims. The title, subtitle, coverage date and sheet size are the exceptions, at the top of `src/poster.py` and `src/content.py`.

| Change | Edit |
| --- | --- |
| Add or remove an entry | `entries.tsv`, then its links, connectors, layout and lineage rows. See the steps below. |
| Correct a fact, date or source | `entries.tsv` or `relationships.tsv`, plus `sources.tsv` |
| Shorten printed wording | `print_title` or `print_note` in `map-layout.tsv` |
| Move a card | `slot` (row 0, 1 or 2) or `x` (0 to 1 across the band) in `map-layout.tsv` |
| Add or change a link | `relationships.tsv` for the claim, `map-connectors.tsv` or `lineage-rows.tsv` to draw it |
| Change a lineage card | `lineages.tsv` for its title and types, `lineage-rows.tsv` for its strands |
| Change the turning points | `turning_point` in `map-layout.tsv` |
| Change the chemical types or the "Before the chart" note | `chemical-types.tsv`, `before-chart.tsv` |
| Rename or recolor a lane | `lanes.tsv` |
| Change time bands | `time-bands.tsv`. Years must join up and widths must total 3,096 units at either sheet size. |
| Record research | `sources.tsv`, `candidates.tsv`, `evidence-review.tsv` |
| Change the sheet size | `DEFAULT_SIZE` in `src/content.py`, then `make release` |
| Advance the coverage date | `COVERAGE` in `src/poster.py`, after rechecking entries about the present |
| Publish a print edition | The release tag and fingerprint in `src/poster.py`. See [print releases](../CONTRIBUTING.md#print-releases). |

## Add an entry, step by step

This example promotes a candidate. The row values are invented to show the format. Fields are separated by tabs in the real files.

1. **Source.** Add a row to `sources.tsv` and record what you read.

   `smith2020 | 1 | Peer-reviewed study | Smith 2020, Title | https://doi.org/… | Partial | 2027-01-15 | Pages on dating read.`

2. **Entry.** Add a row to `entries.tsv` using the candidate's ID. Set that candidate's `decision` to `Promoted`.

   `hemp_textiles | Hemp cloth | c. 3000 BCE | -3000 | Fiber | | Map | Cannabis | | | | One-sentence summary. | China | What the evidence covers | F | verified | Limits of the claim. | smith2020`

3. **Link.** Add a row to `relationships.tsv`. `rank` 1 is the strongest input to that target.

   `early_seeds | hemp_textiles | Influence | | | 1 | What carried over | verified | Limits of the claim. | smith2020`

4. **Map.** To draw the link, add the pair to `map-connectors.tsv` with `Route` or an unused letter such as `Letter D`. Add a `map-layout.tsv` row only if the default position or wording needs help.

5. **Lineage card.** For a plant in one of the nine lineages, add or extend a strand in `lineage-rows.tsv` and set the entry's `lineage`. Use `>` between steps and commas for inputs that share a step. A colon gives a shorter label.

   `8 | 1 | COOKIES | og_kush, durban_poison:Durban line > gsc | One or two sentences.`

   Every neighboring pair needs a row in `relationships.tsv`.

6. **Check and build.** Run `make research` for a quick table check, then `make`. Look at the result at print size.

7. **Refresh.** Run `make release` and `make check` when the change is ready to commit.

### When the build stops

| Message | What to do |
| --- | --- |
| Expected *n* fields, found *m* | Count the tabs on that line. |
| Verified needs a tier 1–3 source read directly | Open the source, or set the row to `draft`. |
| A cross has two parents | Mark the older sources `Ancestor`. |
| The key and the poster disagree | A new mark needs wording in the key. See [the key](reconstruction.md#the-key). |
| Background notes are leads and cannot be cited | Find the source behind the note. |
| Cards do not fit in one row | Set a different `slot`, move one entry to a lineage card, or try `make SIZE=48x32`. |
| Needs shorter wording or a wider card | Set `print_title`, or shorten the note. |
| No clear path | Move a card with `slot` or `x`, or use a letter. |
| No matching row in relationships.tsv | Record and source the link before drawing it. |

## Help contributors through the workflow

A verified local PDF is a useful result by itself. Bring in branches, forks and pull requests only when someone wants to share a change, and say where the work is at each step. A build prompt, approval for a fork's checks and permission to merge are different actions by different people. See [CONTRIBUTING.md](../CONTRIBUTING.md).
