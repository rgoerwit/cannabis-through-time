# How research gets onto the poster

Material arrives faster than it can be checked, and much of it will never be printed. This process keeps the raw material, the open questions and the proven claims in separate places.

```text
docs/ background files, papers, links
   → sources.tsv        what it is, how reliable, how much was read
   → candidates.tsv     leads worth checking, each with a question and a score
   → evidence-review.tsv  errors and conflicts found along the way
   → verify             open the source behind the claim
   → entries.tsv and relationships.tsv   verified claims
   → map, lineage card or register       a separate space decision
```

## 1. Find material

Drop background files into `docs/`. Any format is fine and nothing needs tidying first. Files there may be incomplete or wrong. The project guides also live in `docs/`, and `make research` knows to skip them. Put anything private in `docs/internal/`, which Git ignores.

When searching for more, start from the gaps. `make research` counts entries by lane, the time bands show empty stretches, and the [botany guide](botany-guide.md) lists the stages the poster has to cover. Look for the best source of each kind:

| Subject | Look for |
| --- | --- |
| Evolution and dispersal | Pollen and fossil syntheses, molecular-clock studies |
| Domestication and breeding | Genome studies, archaeobotanical reports, breeders' own dated records |
| Ritual and daily use | Excavation reports, residue chemistry, scholarly translations, ethnobotany |
| Medicine and chemistry | The original paper, controlled trials, systematic reviews |
| Fiber, seed and food | Textile and naval history, agricultural statistics |
| Growing methods | Agronomy papers, dated surveys, regulator reports |
| Law and trade | The statute, treaty or decree itself, then an official summary |

For old writing in any language, follow [Finding cannabis in old texts](historical-texts.md).

### Survey the shelf

Once or twice a year, look at what is actually sold and add dated rows to [market-snapshot.tsv](../data/market-snapshot.tsv). Keep the old rows. Look at several store menus, at least one national sales ranking, US and European seed companies, and the official hemp variety lists. `make research` then reports names sold in two or more places that the poster lacks, and parents that several pedigrees share but nobody has charted. `make scores` ranks the plants by sales and by breeding influence, using the rules in [market scoring](market-scoring.md). The [selection steps](architecture.md#named-plants) take it from there.

## 2. Register it

Give every file, paper or page one row in [sources.tsv](../data/sources.tsv), including pages that would not open, with the reason. `make research` turns the table into a readable [bibliography](bibliography.md). Look there before searching for a source again.

| Tier | What it covers | Can support a claim? |
| --- | --- | --- |
| 1 | Original study, statute, treaty, official report or historical text | Yes |
| 2 | Scholarly review or book, official summary, institutional announcement | Yes |
| 3 | Careful journalism, professional guide, museum page | Yes, until something better is found |
| 4 | Trade press, seed sellers, oral history, forums | As `reported` or a draft, never `verified` |
| 5 | Unsourced notes, AI-written overviews, encyclopedias used as a starting point | No. It supplies leads. |

`read_extent` records what someone actually opened: `Full`, `Partial`, `Abstract`, `Secondary` (known only through another account or a search summary) or `Unread`.

## 3. Turn it into candidates

Pull out claims that could change the chart and add them to [candidates.tsv](../data/candidates.tsv). Each needs a specific question, such as "Which finds were identified by microscopy or DNA?" Score four things from 0 to 3.

| Field | Weight | 0 | 3 |
| --- | --- | --- | --- |
| `explains` | 3 | An isolated fact | Shows how one major stage led to another |
| `gap` | 2 | The chart already covers it | Fills an empty lane, period or region |
| `evidence` | 2 | No source yet | A strong source is already in hand |
| `prominence` | 1 | Few readers would miss it | Widely known, or affected a great many people |

The highest possible score is 24. The score sets the order of research. It does not decide what is printed, and a famous story with weak evidence can rank high because it needs checking.

| Decision | Meaning |
| --- | --- |
| `Verify` | Check this next |
| `Queue` | Worth keeping, not urgent |
| `Promoted` | Now in `entries.tsv` under the same ID |
| `Register` | Checked and kept as research, not planned for the poster |
| `Reject` | Checked and set aside. Keep the row and the reason so it is not researched twice. |

## 4. Verify

Open the source behind the claim, not another page that repeats it. Confirm the exact wording, date, place and scope, then check four common traps:

- **Estimates printed as facts.** Molecular-clock and genome dates come with wide ranges. Print "c." and keep the range in `evidence_note`.
- **"First" and "oldest."** New finds overturn these. State the date and let the timeline show the order.
- **Presence taken as use.** A seed or pollen grain shows the plant was there. Cultivation, clothing and intoxication each need their own evidence.
- **Samples taken as the whole.** Police seizures, one country's market and one clinical trial do not describe all cannabis.

An entry becomes `verified` when it cites at least one tier 1–3 source read as `Full`, `Partial` or `Abstract`. A tier 4 source read directly can support `reported`, which prints with its own mark. The build enforces both. It cannot tell whether the source truly supports the claim, so that judgment is yours.

Record each competing answer in [claim-variants.tsv](../data/claim-variants.tsv). Use [evidence-review.tsv](../data/evidence-review.tsv) for comparisons, corrections and what could settle a question. Weigh sources for the specific claim. Check the identity of the plant or sample, the event actually dated, directness, date of testimony, commercial interest and independence. Several sellers repeating one account provide one line of evidence. Record why you favor an answer and retain the contrary account.

## 5. Decide on a place

A verified claim still has to earn its space. Apply the [inclusion tests](architecture.md#decide-what-earns-a-place), then follow the [step-by-step guide](architecture.md#add-an-entry-step-by-step).

## Starting point, December 2026

The first two background files were registered as tier 5. They share an outline, carry no reference list and differ on several dates. They are useful for leads on origins, taxonomy and prohibition history. Much of their pharmacology is off topic. The errors found so far are in the evidence review.

A third file, a PDF with references, was added later. Read [Corrections to the background PDF](background-corrections.md) before using anything in it.

They say little or nothing about Africa, women's and household uses, food and building materials in detail, present-day growing methods, or the size of the current industry. Those are the best places to look next.

The starter entries were checked mainly at abstract level. That is enough for a short label and too little for a detailed caption. Extra findings that have no row yet are in [starter-research-notes.md](starter-research-notes.md).
