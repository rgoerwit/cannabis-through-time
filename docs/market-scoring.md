# Score what sells and what breeders use

Use this method to decide which cultivars earn space on the poster. It asks two questions and keeps the answers apart, because the best sellers are often not the plants breeders build on. Run `make scores` to see the current result.

## What the evidence can show

No public source gives complete sales by cultivar. The survey in `market-snapshot.tsv` combines partial sources, and each has a known slant.

| Signal | What it measures | Main limit |
| --- | --- | --- |
| `Sales` | Checkout or state agency data | Often one leader for each state, with no figures |
| `Orders` | Orders on one platform | Only that platform's customers |
| `Store menu` | What one store stocks | Local taste. A listing is not a sale. |
| `Seed catalog` | What growers are offered | A default order may be paid or arbitrary |
| `Award`, `Official list` | Recognition or registration | Earns no sales points |

A name is not a genotype. Stores sell different plants under one name, so a score describes the name and its reported pedigree. We have found no acreage by cultivar, so do not claim that a high score proves wide cultivation.

## Sales score

Count `Same name` rows observed in the 24 months up to the newest row. Leave out hemp seed. Older rows stay in the table as history.

| Evidence | Points |
| --- | --- |
| Rank 1–3 on a national list | 3 |
| Any other place on a national list | 2 |
| Named in 1, 2–3, or 4 or more state lists | 1, 2 or 3 |
| Each store menu | 1, at most 2 in all |
| Each seed catalog | 1, at most 2 in all |

A publisher gives its best national or state result once, so it adds at most 3 points. Do not score a list that blends other publishers' lists. Register it in `sources.tsv` and say why it was left out.

## Breeding score

Start from each plant in the survey, including `Descendant` listings and awards, and walk back through `cultivars.tsv`.

- Give each parent 1 point.
- Give each older ancestor half a point, however far back.
- Halve the credit if any step on the way is `Disputed`.
- Count each surveyed plant once for each ancestor.

The score depends on which pedigrees we have traced. A low score can mean missing research. Older plants have also had longer to leave descendants, so compare landraces only with one another.

## Decide with both

Three points or more counts as high.

| Sales | Breeding | Group | Usual place |
| --- | --- | --- | --- |
| High | High | Sells and breeds | Map, with arrows in and out |
| Low | High | Mostly breeds | Map, as a hub |
| High | Low | Mostly sells | Map, as an endpoint with an arrow from a parent |
| Low | Low | Neither | Lineage card or register, unless an exception applies |

Keep a low scorer on the map when it links a hub to a high scorer, or when its `reason` is `Trait` or `Use`. Every cultivar in the breeding lane still needs an arrow. If a best seller has no charted relative, look for the missing ancestor before leaving it out.

The score advises and does not decide. A one-point gap means little with evidence this thin. Look at both lists that `make scores` prints at the end, compare each plant with its neighbors, and record the reason for a removal in `evidence-review.tsv`. Propose placement changes before making them.

## Refresh the survey

1. Look for new state sales lists, Leafly's yearly list, and other checkout data. Add menus and catalogs from places the survey lacks.
2. Open each page. Record its scope, dates and method in `sources.tsv`.
3. Append dated rows. `Sales` and `Orders` rows need a `market` (`US` or `US and Canada` for a national list, otherwise the state) and a `rank` within it. Keep earlier rows.
4. Match names to `cultivars.tsv`. Leave doubtful names blank. Add a roster row, with parents, for a name that keeps turning up.
5. Run `make research`, then `make scores`. Check whether one publisher or region drives a change.

The rules live in `scripts/market_scores.py`. If you change them, change this page and the tests with them.

## Known gaps, December 2026

- Both store menus are from Minnesota, and most catalogs are Dutch, Spanish or American.
- The state sales list dates from January 2026 and names only one leader for each state.
- Canada and Europe have no current sales list in the survey.
