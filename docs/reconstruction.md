# Reconstructing Cannabis Through Time

Use this guide to rebuild the poster's logic, or to brief an assistant that cannot see the repo. Work as a careful plant historian writing for curious general readers. Ask what changed in the plant or its use, how anyone knows, and what it led to.

## Time

| Band | Editorial job |
| --- | --- |
| Before 10,000 BCE | Ancestry and wild dispersal |
| 10,000 BCE–499 CE | Domestication, the split into types, ritual, early texts |
| 500–1799 | Spread through trade and empire, first botanical names |
| 1800–1936 | Landraces described, Western medicine, colonial inquiry, first bans |
| 1937–69 | Prohibition and early chemistry |
| 1970–95 | Hybrids, new growing methods, receptor science |
| 1996–2015 | Named cultivars, legal reform, rising potency |
| 2016–26 | Genomes, legal markets, present-day growing |

The bands from 1970 on fill about half the width. The 1937 line marks the start of denser modern coverage. Each band has its own scale, and the footer says so. Use the date of the event. For a finding about the past, use the past date if the entry is about what happened, and the publication date if the entry is about the study. If nobody knows when a cultivar appeared, print "undated" and use `year` only to place it after its parents. If an award or first sale sets a limit, print "by 2019."

Write dates readers can use: "c. 12,000 years ago," "c. 500 BCE," "1893–94." Keep ranges and error margins in the notes.

A short note at the upper left, from `before-chart.tsv`, covers plant history older than the split from hops.

### Turning points

A numbered row above the bands lists the key events: the split from hops, domestication, the split into hemp and drug types, and later events in science, breeding and law. Each number repeats on its card. Set the short label in `turning_point` in `map-layout.tsv`, and the numbers follow by date. Two or three fit in one band.

## Lanes

| Lane | Covers |
| --- | --- |
| Wild origins | Ancestry, dispersal, wild relatives |
| Domestication | Founding gene pools, split into types |
| Names & genomes | Classification, inheritance, sequencing |
| Fiber, seed & food | Cord, cloth, paper, oil, grain, building materials |
| Ritual & social use | Burial, religion, custom, recreation |
| Medicine & chemistry | Remedies, compounds, receptors, trials |
| Breeding & cultivars | Landraces, hybrids, named cultivars, potency |
| Growing methods | Field, greenhouse, indoor, clonal and seedless growing |
| Law & trade | Taxes, bans, treaties, legal markets |

Choose the lane for what the entry mainly explains. `also_lane` prints "Also: …" for a second one. Breeding is about changing the plant's genes. Growing methods are about how a given plant is raised.

## Links

Green lines show plant descent. Blue and ochre lines show everything else, so a borrowed name never looks like a pedigree.

### Descent, by strength of evidence

| `strength` | Mark | Requires | Row status |
| --- | --- | --- | --- |
| `Strong` | Wide solid line, filled arrow | DNA, fossils or breeding records, in a tier 1–3 source | `verified` |
| `Reported` | Dashed line, filled arrow | A named grower's account, or trade accounts that agree | `reported` |
| `Disputed` | Thin dotted line, hollow arrow | Accounts that conflict, or a story with no named source | `reported` |

Move a link up when better evidence turns up. Repetition by many sellers does not count, because they copy one another.

### Two parents

A cross has two immediate parents. Give those links the `role` of `Parent`. The build allows two for each cultivar and no more. Landraces and earlier cultivars further back are `Ancestor`. Cuttings of one plant share its name and get no link of their own.

On a lineage card, a small × joins the two parents. When a parent has no entry, write it as `?:Name` in the sequence. It prints in a dotted box with a disputed line.

### Other links

| Type | Mark | Requires |
| --- | --- | --- |
| `Influence` | Blue dash-dot line, open arrow | A source showing that one thing led to, informed or supplied another |
| `Naming` | Blue dotted line, open diamond | A name or classification passed on, whatever the ancestry |
| `Parallel` | Ochre dashes, no arrow | A real resemblance, with no link claimed |
| `Proposed` | Not drawn | A plausible idea awaiting evidence. Register only. |

The arrow points forward in time.

## Lineage cards and chemical types

Nine cards below the map follow the main plant lineages. A blue tab such as P5 on a map card names its lineage card.

| Card | Lineage | Main type | Basis |
| --- | --- | --- | --- |
| P1 | Fiber and seed hemp | III, some I and II | Measured |
| P2 | South Asian and tropical plants | I | Measured in landraces |
| P3 | Afghan and hashish plants | I, some II | Measured ratios. The mapping to II is this project's reading. |
| P4 | Skunk, Haze and Dutch seed | I | Seller listings |
| P5 | Blue, purple and fruit | I | Seller listings |
| P6 | Chemdog, Diesel and OG Kush | I | Seller listings |
| P7 | Cookies, Gelato and Runtz | I | Seller listings |
| P8 | Mints, Cakes and citrus Cookies | I | Seller listings |
| P9 | CBD lines and autoflowering | III, some II | Seller listings |

Each strand runs from the oldest plant to one a reader may find in a store. A cultivar outside the nine families has no blue tab, and its own card gives its parents.

The strip above the cards explains Types I to V, which describe the ratio of THC to CBD. They are chemical groups and do not show ancestry, so one lineage can hold several. THCV and CBDV are a separate inherited trait and are marked `+`. Published work has no agreed IIa or IIIb. If a group needs dividing, use plain words such as "III · hemp" and "III · resin."

## The key

The key at the top must explain every outline, fill, badge and line on the poster. It is drawn from the marks actually used, and the audit stops the build if the key and the poster disagree. When adding a new mark, add its wording to `BOX_KEY`, `LINE_KEY` or `EVIDENCE_KEY` in `src/poster.py`.

## Names that cause trouble

The [botany guide](botany-guide.md) separates wild, feral, cultivated and domesticated.

- **Sativa and Indica** are botanical names and also store labels. The labels do not predict ancestry. State which sense is meant.
- **Hemp and marijuana** are legal and commercial categories for one species. The 0.3% THC line began as a taxonomic convention.
- **Strain** is everyday usage. Prefer *cultivar* for a named, bred line and *landrace* for a locally adapted traditional population.
- **Ruderalis** may mean wild, feral or a formal name. Say what the source means.

## Boxes

| Mark | Meaning |
| --- | --- |
| Thin outline | Event, finding or landrace |
| Dark outline | Named cultivar. In the breeding lane it shows date, breeder and parents. Elsewhere the last line gives its type and breeder, or its parents if no breeder is named. |
| Blue dashed outline | Another organism, or a compound made by one |
| Green dot | On sale under its own name in the latest shelf survey |
| Rust numeral | Chemical type, on breeding cards |
| Dotted outline | A plant named in an account, with no entry of its own |
| Tinted fill | A suggested starting point. Use it for five or six entries. |
| Left stripe | The color of its lane |
| Numbered diamond | A turning point |
| Small open circle | A draft |

The letter after the date gives the main kind of evidence: G genetic, F fossil or archaeological, C chemical, D documentary, T trial or experiment, R reported by growers or sellers.

Credit a breeder or firm when the person claimed the work in public or a source credits them. Otherwise print "Unknown," "Not named" or "Disputed." Use working names if that is how the person is known.

## Worked examples from the starter chart

| Entry | Main input | How the poster tells it |
| --- | --- | --- |
| East Asian domestication | Wild Asian populations | Descent route. The note says a single origin is debated. |
| Average THC triples | Seedless flower | Influence route from the growing lane. |
| Girl Scout Cookies | OG Kush and a Durban line | Two reported parents, joined by × on card P7. |
| Skunk #1 | Afghan, Colombian and Mexican landraces | Reported ancestors. The account describes more than one cross. |
| One species, two subspecies | The names of Linnaeus and Lamarck | Naming marks. Neither is an ancestor of the other. |
| US hemp set by delta-9 THC | The 1976 taxonomy | Influence route for the 0.3% figure. The 2025 amendment follows from it. |
| Jirzankal braziers | None shown | Parallel to two other burial sites. No arrow. |

These entries show the system working. They are not a finished selection. Replace them freely as research improves.

## Page geometry

The drawing is 3,456 units wide at both sizes and is scaled to the paper. Because 32 × 24 is taller for its width, it gets taller lanes and larger map type before scaling. Table values such as `x`, `slot` and `width_pt` work for both.

| | 32 × 24 inches | 48 × 32 inches |
| --- | --- | --- |
| Drawing height | 2592 units | 2304 units |
| Row height, breeding lane | 56, 48 | 40, 48 |
| Card height, breeding lane | 46, 40 | 32, 40 |
| Cards per row in one cell | One, or two in bands at least 344 wide. Three in the breeding lane. | Two, or three in the breeding lane |
| Cultivar name in print | about 9 points | about 13 points |
| Smallest pedigree text in print | about 5 points | about 7 points |
| Lineage card height | 164 | 188 |

Measurements run from the upper left. Content spans x = 54 to 3400. Time bands start at x = 304, and lanes start at y = 304. `rows` in `lanes.tsv` sets the rows in each lane. Card edges and routes sit on an 8-unit grid that leaves a clear channel between rows. Lineage cards are 1106 units wide, in three columns and three rows below the map. A card holds three strands with paired parents, plus one plain strand.

## Proof checks

At actual print size:

- Read the smallest label on every changed card.
- Trace each changed route in both directions and match each letter at both ends.
- Confirm that each line type agrees with the evidence behind it.
- Read the key against the map and the lineage cards.
- Check that estimates say "c." and present-day claims carry a date.
- Look at the whole sheet for lanes, periods or regions that are empty or crowded.
