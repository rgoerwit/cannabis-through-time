# Posters for a particular place

You can make a version of the poster built around what one store sells, one grower raises or one lab studies. Its plants are added to the family tree where they fit and marked with a gold star. Staff can use it to answer questions and show how today's plants came to be.

The [README](../README.md#build-a-facility--or-business-specific-version) walks through making one. This page covers everything else.

## Common changes

| You want | Do this |
| --- | --- |
| "Grown here" or "studied here" beside the star | Add `KIND=Cultivation` or `KIND=Research` when you start it, or change `kind` in `data/settings.tsv` |
| A different line under the title | Change `subtitle` in `data/settings.tsv` |
| The smaller sheet | Change `size` to `32x24` in `data/settings.tsv` |
| A reminder of where the menu is | Add `MENU=https://…` when you start it, or edit `data/sites.tsv` |
| A plant shown or hidden whatever the menu says | Add a row to `data/choices.tsv` |
| To stop redrawing one | Change `status` to `Paused` in `data/settings.tsv` |
| To delete one | Delete its folder |

After any change, run `make facility NAME=…` again.

## Where everything is

```
facilities/river-road-growers/
├── menu.txt      the plant names, the only file you have to edit
├── poster/       the finished PDF, SVG and preview
└── data/         settings, matches and layout
```

Git ignores the whole `facilities/` folder, so these posters stay on your computer. Back them up yourself. The commands are shared, but the places they describe are not.

## Keep it current

- **When the main poster changes**, nothing extra is needed. `make` and `make release` redraw every facility poster after the main one. `make facilities` redraws only those.
- **When the menu changes**, edit `menu.txt` and run `make facility NAME=river-road-growers`. Plants that left the menu lose their star.
- **When a menu is due**, the build says so. Read it again, then save `menu.txt` even if nothing changed. The date you saved it becomes the date on the poster. Thirty days is the default.

No command goes online. Reading a menu takes a person or an assistant.

## If a plant is missing

The command lists names it couldn't find. It ignores capitals, spaces and hyphens, but otherwise wants an exact match, because a longer name such as MAC Stomper is a different plant from MAC.

- **It's a plant we have under another name.** Put our ID for it in the `subject_id` column of `data/focus.tsv`, and `Same name` in `match`.
- **We don't have it.** Follow the [research steps](research-intake.md), then add it to `cultivars.tsv` and `entries.tsv` in the main `data/` folder, with placement `Register`. Its parents go in `relationships.tsv`. Leave the facility's name out, because that folder is shared.
- **It's a product or house name.** Leave it unmatched.

A plant needs a recorded parent or descendant to go on the family tree. About five added plants stay easy to read.

## Keep it educational

The plants on the menu decide what appears, never how it's described. Leave out prices, offers, product brands and "best seller" claims. Print a place's name only if it agrees.

## Fine tuning

The files in `data/` are tables with one tab between fields.

| File | What you can change |
| --- | --- |
| `settings.tsv` | `subtitle` (the line under the title), `size` (`48x32` or `32x24`), `mark_label` (the star's label), `kind`, and `status` (`Paused` stops rebuilding it) |
| `sites.tsv` | Menu addresses, and `refresh_days` before a reading is due |
| `focus.tsv` | How each name was matched. `Descendant` records a further cross without giving its parent a star |
| `choices.tsv` | Plants to `Include` or `Exclude` whatever the menu says, with a reason. An Include can fix a `slot` and `x` |
| `layout.tsv`, `connectors.tsv`, `manifest.json` | Nothing. The command writes these |

A facility poster can't change a date, parent, source or turning point, and it passes the same checks as the main poster. If a plant has no room, the command first leaves out up to two arrows, then removes the plants with the lowest [market score](market-scoring.md) from that period.
