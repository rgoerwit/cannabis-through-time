---
name: score-market
description: Survey which cannabis cultivars sell, score their sales and breeding influence separately, and propose which ones Cannabis Through Time should chart.
---

# Score the market

Work from the repository root. Read [Score what sells and what breeders use](../../../docs/market-scoring.md) first. It holds the rules, limits and known gaps.

1. **Start.** Run `make scores` and note the date and spread of the current survey. If the user only wants to know where things stand, report that and stop.
2. **Survey.** Look for newer state, checkout and order rankings, then menus and catalogs from places the survey lacks. Open each page and note its scope, dates and method.
3. **Test.** Reject a list that repeats or blends another publisher's list. Register it with the reason. Leave doubtful name matches blank.
4. **Record.** Follow [add-research](../add-research/SKILL.md) to add sources, dated survey rows and missing roster plants with their reported parents. Keep earlier rows.
5. **Score.** Run `make research`, then `make scores`. Check whether one publisher, region or disputed pedigree drives a result.
6. **Propose.** Compare the scores with the poster. List what to add, move or remove, with each plant's two scores, the arrow it would have, and what the poster would lose.

Report the limits with the scores. Stop at the proposal unless the user has approved chart changes. For approved changes, follow [update-poster](../update-poster/SKILL.md).
