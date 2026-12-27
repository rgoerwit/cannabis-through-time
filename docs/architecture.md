# Editorial and technical architecture

This is the main guide to what goes on the poster and how a change moves from a table to the print file. The [reconstruction guide](reconstruction.md) covers taxonomy, marks and geometry. The [research guide](research-intake.md) covers finding and checking material. The [data dictionary](data-dictionary.md) defines every field.

## Start from the present and trace backward

A reader arrives knowing something about cannabis today: a store label, a hemp shirt, a CBD bottle, a news story about a law. The poster lets them follow it back. Time reads left to right. Research usually runs the other way, from a familiar present-day feature to the event or lineage that best explains it.

Three stories run together, and the best entries connect them:

- **The plant.** Ancestry, dispersal, domestication, breeding and genetics.
- **The grower.** Fields, landraces, seedless flower, cloning and indoor production.
- **Society.** Fiber, food, ritual, medicine, law and trade.

The plant and the grower come first. The [botany guide](botany-guide.md) lays out the stages from wild plant to present-day crop, with the question each one should answer.

Include social movements, news and shifts in attitudes when they explain access, demand, policy, uses or grower choices. A documented change in attitudes can stand on its own. An influence arrow needs a source connecting the particular events.

Recent bands get more room per year. Deep time gets one band, because a few well-chosen points carry it. An older entry belongs when it explains something later or gives needed orientation.

## Decide what earns a place

The poster answers one question for a gardener, a botanist or a patient at a dispensary counter: where did this plant come from? So the choice of plants starts at the shelf and works back.

### Named plants

Every cultivar on the poster needs a `reason` in `entries.tsv`. The build tests the first two against the data. The other two are judgments, so the summary has to make the case.

| Reason | Test |
| --- | --- |
| `Leading` | Its own name appears in a published sales ranking, places at a major award, or turns up in two independent stores or seed catalogs. Report the scope of the ranking. |
| `Ancestor` | It explains something later. A plant in the survey descends from it, or two plants on the poster do. It need not be sold today. |
| `Trait` | It is the clearest case of a trait that changed the crop, such as CBD in place of THC, or flowering by age. |
| `Use` | It stands for a major use beyond the flower: fiber, rope, grain, oil or pharmacy medicine. |

Follow these steps in order.

1. **Survey the shelf.** Record what stores, seed companies, sales rankings, awards and official variety lists show in `market-snapshot.tsv`, with the date and place. Mix regions, medical and recreational menus, and US and European seed. One store shows local taste. Paid placement and a catalog's default order are weak signals, so say when that is what you saw.
2. **Tie names to plants.** Match each name to a row in `cultivars.tsv`. Use `Same name` for listings of the cultivar itself and `Descendant` for a documented further cross, such as MAC Stomper from MAC. Check the breeder's description of feminized and autoflowering products before matching them. Leave uncertain cultivar matches blank. Same-name sales rankings, store menus and catalogs support the green sale dot. Awards and official lists support recognition or registration.
3. **Trace back.** Record the two parents, then their parents, until you reach a landrace or an honest "unknown." Record what kind of evidence stands behind each step.
4. **Fill the gaps.** `make research` lists parents that several pedigrees name but the poster lacks, and names sold in several places that are not charted. A missing ancestor shared by two families is worth more than another new cross.
5. **Check the plant, not just the name.** Look for what changed: leaf and habit, flowering, sex, resin, chemistry, use. The [botany guide](botany-guide.md#what-to-record-for-a-cultivar) lists the traits. If a new cross repeats its parents in all of these, the roster is enough.
6. **Score it.** Run `make scores` to see whether it sells, whether breeders build on it, or both. [Market scoring](market-scoring.md) explains the points and the exceptions.
7. **Choose a place.** Compare it with its neighbors, then use `Map`, `Card` or `Register`. Plants that miss the cut stay in `cultivars.tsv` for next time.

### Regional strains and landraces

Include one when a charted family runs through it, even if nobody sells it now. Thai, Colombian and Mexican plants explain Haze and Skunk #1. Hindu Kush explains a name found on dozens of labels. Keep the region in the title or note.

### Everything else

An event, finding or practice must meet at least one of these tests, with evidence cited first.

1. **A turning point.** The plant, how it was grown or how people used it was different afterward, across a wide area or a large population. Name the place, period and evidence of scale.
2. **An important connection.** It explains a link that the poster leaves unclear, such as how a botanical name became a store label or how a field practice became an industry.

Fame alone is not enough, and neither is being first or a colorful story.

### When space runs short

Every cultivar in the breeding lane needs at least one arrow on the map, in or out. The build checks this. A block of names with no lines tells a reader nothing about where a plant came from. Choose fewer plants with traceable parents over more names, and keep families on neighboring rows so lines stay short.

Give THC and CBD pedigrees the room first, because that is what most readers come for. The breeding lane has the most rows for this reason. Still, keep the main farm crops in view: European and American fiber lines, oilseed and hemp foods, and the size of the harvest today. Cut a lookalike dessert cross before the last fiber cultivar.

| Placement | Use it for |
| --- | --- |
| `Map` | A stage or plant most readers need in order to follow the story |
| `Card` | A useful step in one lineage that would crowd the map |
| `Register` | Sound research worth keeping off the poster |

Outside the breeding lane, watch the balance. North America, the last fifty years and law have the most written about them. Look for Asia, Africa, food and ordinary growers. An honest gap is better than a weak entry.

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

When a request would add many boxes or lines, explain the cost before editing: smaller labels, longer routes and ambiguous crossings. Offer a swap, a lineage card or a register entry. Nine lanes, eight time bands and nine lineage cards fill the page. `rows` in `lanes.tsv` shares the height among lanes, and the breeding lane has 21 places in each recent band, some of them left empty for arrows. Changing any of them is a redesign, so agree on it first.

### Write each card for a stranger

A reader sees a card for a few seconds and has only its words. The date line prints when and where. The title and note should then answer two questions: who did what, and what does that show about how people used or understood the plant?

- Name the actor or the kind of source, such as a Chinese doctor, a Sanskrit text or a farm manual. Give a name with a role: “French naturalist Lamarck”. When few readers would know the name, put the country or people beside it: “Iran’s shah” in the title, “Shah Tahmasp” in the note.
- A named text, poll or dug-up object can answer “who”. Record the printed words in the `who` field of `map-layout.tsv`. `make research` lists cards that leave out who or where.
- Title the card as history: something happened, was made, found, named or written down. A reader should be able to put the title after its date. “How to make hemp paper” sounds like advice. “Hemp papermaking described” reports that someone wrote it down in the 11th century.
- For a manual, recipe or medical text, the event is the writing. Say that a practice was described, recorded or advised, and put the source and its content in the note. Leave out instructions to the reader and the forms “How to…”, “When to…” and “Why…”, which the build refuses.
- Explain a foreign or technical word, or leave it out.
- For a dug-up find, say in the title what was found, and in the note what it may show about people then.
- Cut a colorful detail that needs a story the card can't tell.
- Say what is in dispute. “Male plant, fruit or flower?” tells a reader more than “debated”.

### Read the whole poster

Before a print edition, read the whole sheet as a first-time visitor. Pick one development, such as pollen and seed from China's farm manual to US seedless flower, and follow it across several places and periods. You should be able to tell which lines mean descent, which mean documented influence, and which only compare two things. If two cards suggest a link that no source supports, take the arrow off and keep the idea in the register as `Proposed`.

### Two sheet sizes

The same tables fill both sheet sizes. Use 48 × 32 inches for wall print and 32 × 24 for a compact preview. Some pedigree text falls below 6 points in the preview. Run `make sizes` after layout changes. Let the user decide any change of default.

## Source-to-output map

```text
data/*.tsv  →  src/content.py        loads the tables and checks every rule that joins them
            →  src/poster.py         places cards and draws matching PDF and SVG in build/
            →  src/map_routing.py    routes around cards and reserves room for destination marks
            →  src/lineage_audit.py  compares the finished SVG with the tables
            →  scripts/export_tables.py   preview and reference tables in build/
            →  make release          stages fresh default-size results and writes the release manifest
            →  make check            verifies the tracked inputs and outputs without print fonts

facilities/<name>/menu.txt, data/   the names, and choices about them. Private, and never facts
            →  scripts/facilities.py     matches names to shared plants, stages and checks each build
            →  scripts/fit_facility.py   finds places and arrows. Writes layout.tsv, connectors.tsv, placement.json
            →  src/content.py            lays those over the shared tables, then the same drawing and audit run
            →  facilities/<name>/poster/     replaced only by a build that passed
```

Facilities depend on the main poster, never the other way round. A fault in one can't fail `make`, `make release` or `make check`.

The code contains no entries, dates or claims. The title, subtitle, coverage date and sheet size are the exceptions, at the top of `src/poster.py` and `src/content.py`.

Routes reserve a straight approach after the final bend, with room for the arrowhead or diamond. Shared destinations use separate ports. Routes also keep clear of the numbered turning-point diamonds. The build checks terminal length, clearance and contact with numbers at each size, and checks that arrows in lineage cards stay apart and meet their box. The audit also compares each arrow's dashes and head with the key, so a disputed link can't be drawn as a sound one. If a route cannot fit, change placement or use a matching letter, then inspect both ends.

See the [editorial roadmap](editorial-roadmap.md) for the layout trials and research priorities.

| Change | Edit |
| --- | --- |
| Add or remove an entry | `entries.tsv`, then its links, connectors, layout and lineage rows. See the steps below. |
| Correct a fact, date or source | `entries.tsv` or `relationships.tsv`, plus `sources.tsv` |
| Shorten printed wording | `print_title`, `print_place` or `print_note` in `map-layout.tsv` |
| Move a card | `slot` (its row, from 0) or `x` (0 to 1 across the band) in `map-layout.tsv`. In the breeding lane, set both for every card in a band, with up to three `x` values. |
| Correct a pedigree, trait or chemistry | `cultivars.tsv`, then the matching rows in `relationships.tsv` |
| Record what stores and seed companies sell | `market-snapshot.tsv` |
| Add or change a link | `relationships.tsv` for the claim, `map-connectors.tsv` or `lineage-rows.tsv` to draw it |
| Change a lineage card | `lineages.tsv` for its title and types, `lineage-rows.tsv` for its strands |
| Change the turning points | `turning_point` in `map-layout.tsv` |
| Change the chemical types or the "Before the chart" note | `chemical-types.tsv`, `before-chart.tsv` |
| Rename, recolor or resize a lane | `lanes.tsv` |
| Change time bands | `time-bands.tsv`. Years must join up and widths must total 3,096 units at either sheet size. |
| Change the named period bars | `periods.tsv`. Bars in one row may not overlap. |
| Record research | `sources.tsv`, `candidates.tsv`, `evidence-review.tsv` |
| Change the sheet size | `DEFAULT_SIZE` in `src/content.py`, then `make release` |
| Advance the coverage date | `COVERAGE` in `src/poster.py`, after rechecking entries about the present |
| Publish a print edition | The release tag and fingerprint in `src/poster.py`. See [print releases](../CONTRIBUTING.md#print-releases). |

## Add an entry, step by step

This example promotes a candidate. The row values are invented to show the format. Fields are separated by tabs in the real files.

1. **Source.** Add a row to `sources.tsv` and record what you read.

   `smith2020 | 1 | Peer-reviewed study | Smith 2020, Title | https://doi.org/… | Partial | 2027-01-15 | Pages on dating read.`

2. **Entry.** Add a row to `entries.tsv` using the candidate's ID. Set that candidate's `decision` to `Promoted`.

   `hemp_textiles | Hemp cloth | c. 3000 BCE | -3000 | Fiber | | Map | Cannabis | | | | | One-sentence summary. | China | What the evidence covers | F | verified | Limits of the claim. | smith2020`

3. **Link.** Add a row to `relationships.tsv`. `rank` 1 is the strongest input to that target.

   `early_seeds | hemp_textiles | Influence | | | 1 | What carried over | verified | Limits of the claim. | smith2020`

4. **Map.** To draw the link, add the pair to `map-connectors.tsv` with `Route` or an unused letter such as `Letter D`. Add a `map-layout.tsv` row only if the default position or wording needs help.

   For a cultivar, first add its row to `cultivars.tsv`, with parents and the basis for them. The build checks that the roster and the descent lines agree.

5. **Lineage card.** For a plant in one of the nine lineages, add or extend a strand in `lineage-rows.tsv` and set the entry's `lineage`. Use `>` between steps and commas for inputs that share a step. A colon gives a shorter label. Put `+` before a plant that joins at that step, such as the second parent of the next cross.

   `7 | 1 | COOKIES | og_kush, durban_poison > gsc, +?:Pink Panties > sherbert | One or two short sentences.`

   Every neighboring pair needs a row in `relationships.tsv`.

6. **Check and build.** Run `make research` for a quick table check, then `make`. Look at the result at print size.

7. **Refresh.** Run `make release` and `make check` when the change is ready to commit.

### When the build stops

| Message | What to do |
| --- | --- |
| Expected *n* fields, found *m* | Count the tabs on that line. |
| Verified needs a tier 1–3 source read directly | Open the source, or set the row to `draft`. |
| A cross has two parents | Mark the older sources `Ancestor`. |
| Leading needs… or Ancestor needs… | Add the evidence to `market-snapshot.tsv`, pick a truer reason, or leave the plant in the roster. |
| The roster and `relationships.tsv` differ | Make `parents` and `ancestors` match the descent rows. |
| `docs/bibliography.md` is out of date | Run `make research`. |
| The key and the poster disagree | A new mark needs wording in the key. See [the key](reconstruction.md#the-key). |
| Background notes are leads and cannot be cited | Find the source behind the note. |
| Cards do not fit in one row | Set a different `slot`, move one entry to a lineage card, or try `make SIZE=48x32`. |
| Needs shorter wording or a wider card | Set `print_title`, or shorten the note. |
| Needs an arrow in map-connectors.tsv | Draw its link, or move the cultivar to a lineage card or the register. |
| No clear path | Move a card with `slot` or `x`, or use a letter. |
| No matching row in relationships.tsv | Record and source the link before drawing it. |

## Help contributors through the workflow

A verified local PDF is a useful result by itself. Bring in branches, forks and pull requests only when someone wants to share a change, and say where the work is at each step. A build prompt, approval for a fork's checks and permission to merge are different actions by different people. See [CONTRIBUTING.md](../CONTRIBUTING.md).
