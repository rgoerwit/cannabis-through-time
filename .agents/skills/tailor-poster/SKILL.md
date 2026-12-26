---
name: tailor-poster
description: Make or refresh the Cannabis Through Time poster for one store, grower or research facility, built around the plants it stocks, grows or studies.
---

# Tailor the poster to a facility

Read the relevant workflow in [Posters for a particular place](../../../docs/facilities.md). Keep facility files and names private. A facility's plants determine which entries receive emphasis. Correct dates, pedigrees, sources and turning points in the shared inputs when authorized. Leave prices, brands, offers and promotional claims out of the poster. Print a facility's name only with its consent.

1. **Start.** Run `make facility NAME=short-name KIND=Retail|Cultivation|Research MENU=address`. Skip this if the folder exists.
2. **Read the menu.** Open each address in `data/sites.tsv` and write the plant names to `menu.txt`, without prices, brands or claims. With several menus, start each list with `[id]`. If a site refuses automated access, ask the user for a list.
3. **Build.** Run `make facility NAME=short-name`. Check each new match. If the plant isn't clearly the same, clear its `subject_id` in `data/focus.tsv` and set `match` to `No match`.
4. **Fill gaps.** Propose which unmatched plants are worth researching, and get the user's approval. Follow [add-research](../add-research/SKILL.md), add what holds up to the shared `data/` with placement `Register`, and run step 3 again.
5. **Look.** Read `poster/report.txt`, and settle each omission and `REVIEW` line. Check the whole poster, the breeding lane and the lineage cards. Fix a poor position in `data/choices.tsv`. Run `make facility-check`. Give the user the PDF's absolute path and say what is unmatched, left out or in dispute.

To refresh, run `make facility-status` and repeat steps 2 to 5 for each menu that is due. Save `menu.txt` even if nothing changed, and with several menus put today's date after the `[id]` of each one you read. A blank list changes nothing. Write `none` to clear one. Open the plant sources it lists as old, correct shared `data/` if they changed, and update `read_date`.
