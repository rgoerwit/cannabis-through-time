---
name: tailor-poster
description: Make or refresh the Cannabis Through Time poster for one store, grower or research facility, built around the plants it stocks, grows or studies.
---

# Tailor the poster to a facility

Read the relevant workflow in [Posters for a particular place](../../../docs/facilities.md). Keep facility files and names private. A facility's plants determine which entries receive emphasis. Correct dates, pedigrees, sources and turning points in the shared inputs when authorized. Leave prices, brands, offers and promotional claims out of the poster. Print a facility's name only with its consent.

1. **Start.** Run `make facility NAME=short-name KIND=Retail|Cultivation|Research MENU=address`. Skip this if the folder exists.
2. **Read the menu.** Open each address in `data/sites.tsv` and write the plant names to `menu.txt`, without prices, brands or claims. If a site refuses automated access, ask the user for a list.
3. **Build.** Run `make facility NAME=short-name`. Check each new match. Clear one in `data/focus.tsv` if the plant isn't clearly the same.
4. **Fill gaps.** Propose which unmatched plants are worth researching, and get the user's approval. Follow [add-research](../add-research/SKILL.md), add what holds up to the shared `data/` with placement `Register`, and run step 3 again.
5. **Look.** Check the whole poster, the breeding lane and the lineage cards. Fix a poor position in `data/choices.tsv`. Give the user the PDF's absolute path and say what is still unmatched.

To refresh, run `make facility-status` and repeat steps 2 to 5 for each menu that is due. Save `menu.txt` even if nothing changed. Open the plant sources it lists as old, correct shared `data/` if they changed, and update `read_date`.
