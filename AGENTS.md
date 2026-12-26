# Cannabis Through Time

This project traces cannabis from wild plant to crop and covers its historical and present-day uses. The default poster is 48 × 32 inches, with a 32 × 24 option. Edit subject matter in `data/*.tsv` and use `src/` for validation, layout and rendering changes.

## Preserve uncertainty

Keep material uncertainty visible in the data and wherever a claim appears on the poster. Record competing dates, pedigrees, identities and attributions in [claim-variants.tsv](data/claim-variants.tsv), with a source and evidence note for each. Use the [uncertainty conventions](docs/reconstruction.md#how-to-show-uncertainty) for labels. Narrow or resolve a dispute only when deeper research or documented weighting of evidence for the specific claim justifies it. Retain the competing evidence and your reasons for the decision.

## Skills

- [add-research](.agents/skills/add-research/SKILL.md) for source intake, fact-checking, market evidence and research priorities.
- [search-old-texts](.agents/skills/search-old-texts/SKILL.md) for finding cannabis in historical writing in any language.
- [score-market](.agents/skills/score-market/SKILL.md) for scoring which cultivars sell and which ones breeders use.
- [tailor-poster](.agents/skills/tailor-poster/SKILL.md) for making or refreshing the poster for one store, grower or research facility.
- [update-poster](.agents/skills/update-poster/SKILL.md) for changing printed content, placement or links.
- [build-poster](.agents/skills/build-poster/SKILL.md) for building, inspecting or refreshing print files.

## Project references

- Use the [data dictionary](docs/data-dictionary.md) for table fields and allowed values.
- Use the [editorial architecture](docs/architecture.md) for inclusion and the [reconstruction guide](docs/reconstruction.md) for dates, lanes and link styles.
- Use the [README](README.md) for setup, [macOS shell notes](docs/macos-shell.md) for platform details and [CONTRIBUTING](CONTRIBUTING.md) for branch and release procedures.

## Editorial constraints

- Preserve the user's background files in `docs/` as unvetted leads. Keep them out of citations and preserve their contents and paths.
- Mark a claim `verified` only after opening a qualifying source that supports the exact wording. Record what was actually read.
- Keep IDs stable. Distinguish genetic descent, documented influence, borrowed names and resemblance. Grade descent `Strong`, `Reported` or `Disputed` and use at most two parents per cultivar.
- Trace cultivars from dated market evidence back to explanatory ancestors. Record each cultivar's `reason`. Score sales and breeding influence separately, as [market scoring](docs/market-scoring.md) explains. If space is tight, prioritize THC and CBD pedigrees while retaining the main fiber, seed and food lines.
- Date present-day claims. Cover law where it changed cultivation, breeding or use. Use the 1937 act, the 2018 hemp definition and its 2025 amendment as the main federal landmarks. Include state-market history when it explains changes in the crop. Keep coverage descriptive and within history, botany and horticulture.

## Facility posters

- [Facility posters](docs/facilities.md) are derived from the main one and redrawn after it by `make` and `make release`. They live in `facilities/`, which Git ignores.
- Never commit, push or publish a facility's files, or name one in shared tables, docs, commits or pull requests.
- They are educational. A facility's plants decide what appears, never how it is described. Leave out prices, brands, offers and promotion.

## Working with the checkout

- Prefer direct APIs, connectors or command-line tools. Ask before using desktop apps or screen control unless the user already requested it.
- Generate `build/` with `make`, the bibliography with `make research`, and the tracked poster and reference exports with `make release`. Keep hand edits in the inputs. `make research` rewrites `docs/bibliography.md`.
- Run `make research` after table edits and `make` after chart edits. Run `make check` before committing. Include the absolute PDF path when delivering a poster build.
- Keep private notes in `scratch/`. Use a feature branch for commits and ask before committing to `main`, pushing or publishing.
