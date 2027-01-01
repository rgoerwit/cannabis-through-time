# Data dictionary

Tables are UTF-8 text with tabs between fields and one header row. Quotation marks are ordinary characters. Entry IDs join the chart tables, and source IDs join everything to `sources.tsv`. List fields use commas. `src/content.py` enforces the rules below.

## Editing rules

- One tab separates fields. A field cannot contain a tab or line break.
- Every row needs as many fields as the header, so empty fields keep their tabs.
- `sources` fields hold source IDs, never web addresses. Register the source first.
- Tier 5 sources can appear in the research tables. They cannot support an entry or relationship.
- `year` is for sorting. Use `date_label` for approximate, bounded, disputed or unknown dates. Record sourced alternatives in `claim-variants.tsv`.
- Printed notes fit in about 50 characters, and printed titles in about 28. Set `print_title` in `map-layout.tsv` when the full title is longer. [Word titles as history](architecture.md#write-each-card-for-a-stranger). A map card can't be titled “How…”, “When…”, “Where…”, “Why…” or “What…”.
- Run `make research` to check every table. It reports the file and line at fault.

## Research tables

| File | Fields |
| --- | --- |
| `sources.tsv` | `id`; `tier` 1–5; `kind`; `title`; `locator`, a web address or a path in this repo; `read_extent` (Full, Partial, Abstract, Secondary, Unread); `read_date`; `notes` |
| `candidates.tsv` | `id`; `proposal`; `lane`; `approx_date`; `lead_sources`; `question` to answer; `explains`, `gap`, `evidence`, `prominence`, each 0–3; `decision` (Queue, Verify, Promoted, Register, Reject); `rationale` |
| `market-snapshot.tsv` | `observed_on`; `source`; `signal` (Orders, Sales, Award, Store menu, Seed catalog, Official list); `name` as listed; `cultivar_id`, empty if unmatched; `match` (Same name or Descendant); `market`, the place measured, `US` or `US and Canada` for a national list; `rank`, only if the source ranks. Orders and Sales rows need both; `form`; `detail`. Same-name Orders, Sales, Store menu and Seed catalog rows from the last 24 months support the green dot. |
| `evidence-review.tsv` | `claim`; `assessment`; `reasoning`; `sources`. Corrections, conflicts and settled arguments. |
| `claim-variants.tsv` | `claim_id`; `subject_id` from the entry or cultivar register; `field` (Date, Pedigree, Identity, Attribution, Chemistry, Other); `question`; `value`; `earliest_year`; `latest_year`; `assessment` (Open, Preferred, Set aside); `evidence_note`; `sources`. |
| `adjacent-topic-review.tsv` | `id`; `decision` (Lineage or Archive); `cannabis_ids` it helps explain; `rationale`; `sources` |

Tiers and scoring are explained in the [research guide](research-intake.md).

### Competing claims

Use one row per distinct answer. Keep `claim_id`, `subject_id`, `field` and `question` the same for the group. Give each answer at least one directly read source from tiers 1–4. Keep an isolated estimate in the entry's evidence note. Put an unresolved question without sourced alternatives in `candidates.tsv`.

- `Open` keeps an answer in consideration. Use it for each live alternative. `Preferred` selects one answer for the stated scope with documented reasons. `Set aside` preserves an answer whose evidence has been outweighed or shown to address a different claim. Each group needs at least one live answer. A group with a preferred answer has no open alternatives.
- Date alternatives may have one or two inclusive year bounds. Use signed integers, with BCE negative. For `by 2008` set only `latest_year`. Use equal values for an exact year. Leave unsupported bounds blank and keep approximate wording in `value`.
- Keep immediate parents together within one account. An alternative may name up to two immediate parents and describe earlier ancestors in its note. The register is independent of printed routes. Update the chart tables when its wording or links should change, and check that any preferred answer agrees with the printed treatment.

## Chart tables

**`entries.tsv`** holds one row for each event, finding, practice or population.

| Field | Meaning |
| --- | --- |
| `id` | Short, permanent, lowercase name |
| `title`, `summary` | Working title and a one-sentence explanation. The summary is not printed. |
| `date_label`, `year` | The date readers see, and a whole number for sorting. BCE is negative. |
| `lane`, `also_lane` | Main lane and an optional second one, by `lane_id` |
| `placement` | Map, Card (lineage card only) or Register |
| `box` | Cannabis for an event, finding or landrace; Cultivar; or Related for another organism or compound |
| `chem_type` | I to V, `+V` for a THCV-rich line, or empty if no source gives it |
| `breeder` | Person or firm credited. Required for a cultivar, even if it is "Unknown" or "Disputed." |
| `lineage` | The lineage card, 1–9, named on its blue tab. The entry must appear on that card. |
| `reason` | Leading, Ancestor, Trait or Use. Required for a cultivar. See [what earns a place](architecture.md#named-plants). |
| `region`, `evidence_window` | Where it applies, and what the evidence covers or its as-of date |
| `evidence_code` | G genetic, F fossil or archaeological, C chemical, D documentary, T trial or experiment, R reported by growers or sellers |
| `status` | verified, reported or draft. Reported goes with evidence code R. |
| `evidence_note`, `sources` | Limits of the claim, and source IDs |

**`cultivars.tsv`** is the roster: one row for each named plant or landrace, on the poster or not. Leave a field empty when no source gives it.

| Field | Meaning |
| --- | --- |
| `id`, `name`, `short_name`, `other_names` | Shares its `id` with `entries.tsv` when charted. The short name prints in other plants' pedigrees. |
| `origin` | Where it was bred or grown |
| `maintained_as` | Clone or Seed |
| `sex_type` | Dioecious, Monoecious or Unisexual |
| `flowering` | Short-day or Day-neutral |
| `leaflets` | Usual number per leaf |
| `cannabinoids`, `lead_terpene` | As the source reports them. Seller averages are not lab surveys. |
| `uses` | Flower, Resin, Extract, Fiber, Rope, Seed |
| `parents` | At most two, by `id`, or `?:Name` for a plant with no row |
| `ancestors` | Older sources, when the immediate cross is unknown or there were several |
| `pedigree_basis` | Genotype, Record (breeding institute), Breeder (own account), Seller, Disputed or Unknown. It limits how strong a line of descent can be. |
| `notes`, `sources` | Limits and conflicts, and source IDs |

| File | Fields |
| --- | --- |
| `relationships.tsv` | `source_id`, `target_id`; `type` (Descent, Influence, Naming, Parallel, Proposed); for Descent only, `strength` (Strong, Reported, Disputed) and `role` (Parent, at most two for each cultivar, or Ancestor); `rank` among the target's inputs; `contribution`; `status`; `evidence_note`; `sources`. Record each pair once. |
| `map-connectors.tsv` | `source_id`, `target_id`; `style`, either `Route` or `Letter A` through `Letter Z` |
| `map-layout.tsv` | Optional overrides: `slot`, the card row from 0; `x` 0–1 across the band (in the breeding lane, set both for every card in a band, with up to three `x` values); `highlight` yes; `print_title`; `print_place`, a shorter place for the date line than the entry's `region`, or `-` for none; `print_note`; `who`, the words on the card that name the person, group or source, or `-` when the evidence letter is enough, as for a DNA study or a dig. The build stops if the finished card doesn’t print those words. It doesn’t judge whether they are enough; `turning_point`, the short label for the numbered row. Leave a field empty to use the default. A card with one letter prints it beside the date in place of the place name, above its note. A card with more prints them in place of its note. A cultivar prints its type and breeder, and in the breeding lane its parents. A cultivar kept in the register may have a row with only a `print_note`, which replaces its parents on any facility poster that adds it. |
| `lineages.tsv` | `panel` 1–9; `title`; `main_types` and `also_types`, such as `I, II`; `type_note`; `status`; `evidence_note`; `sources` |
| `lineage-rows.tsv` | `panel`; `row`; `strand` heading; `sequence`, such as `a, b > c:Short label`; `caption`. Use `?:Name` for a plant with no entry and a leading `+` for one that joins at that step. |
| `chemical-types.tsv` | `id` I to V, or a leading `+` for a separate trait; `label`; `description`; `status`; `evidence_note`; `sources` |
| `before-chart.tsv` | `label`; `date_label`; `status`; `evidence_note`; `sources` |
| `lanes.tsv` | `lane_id`; `printed_name`; `description`; `rows` of cards; `stripe` and `fill` colors |
| `time-bands.tsv` | `label`; `first_year`; `last_year`; `width_pt`, in drawing units; `era` (Earlier or Modern, which sets the shading) |
| `periods.tsv` | `label`; `row`, 0 to 2; `first_year`; `last_year`; `start_edge` and `end_edge` (Dated or Loose, which prints a broken end); `lane`, which sets the color |

## Generated tables

`make release` writes these to `data/reference/`. Do not edit them.

| File | Records |
| --- | --- |
| `entry-roster.tsv` | Every entry with its lane, lineage card and audit result |
| `cultivar-roster.tsv` | Every named plant with its breeder, reason and whether it is on the poster or on sale |
| `relationships.tsv` | Every link with titles and where it is drawn |
| `ranked-inputs.tsv` | Inputs to each entry, strongest first |
| `map-entries.tsv`, `map-routes.tsv`, `lineage-rows.tsv`, `turning-points.tsv` | Exact printed text, positions and connections |
| `chronology.tsv` | Time bands with positions and entry counts |

Use `make research` to see the live candidate queue.

Facility posters have their own small tables. They choose, place and mark shared plants and never hold a fact about one. Their fields are described in [Posters for a particular place](facilities.md).
