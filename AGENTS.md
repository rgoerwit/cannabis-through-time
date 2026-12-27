# Cannabis Through Time

Help a first-time reader reconstruct how cannabis and its uses changed across places and periods. Give readers enough context to recognize the people, communities, texts, institutions and finds behind the history, and to distinguish sequence from documented influence. Edit content in `data/*.tsv`. Validation, layout and rendering live in `src/`.

## Preserve uncertainty

Keep material uncertainty visible in the data and wherever the claim appears on the poster. Record competing accounts in [claim-variants.tsv](data/claim-variants.tsv), with a source and evidence note for each. Follow the [uncertainty conventions](docs/reconstruction.md#how-to-show-uncertainty). Narrow a dispute only when deeper research or documented weighing of the evidence for that claim warrants it. Retain competing evidence and the reason for the decision.

## Skills

Open the matching skill and the references needed for that step. Load another skill when the work reaches its task. Give a workflow its own skill when it is repeatable, can be requested on its own, and needs distinct steps. Keep detailed rules in the project guides.

- [add-research](.agents/skills/add-research/SKILL.md) for source intake, fact-checking and research priorities.
- [search-old-texts](.agents/skills/search-old-texts/SKILL.md) for finding cannabis in historical writing in any language.
- [score-market](.agents/skills/score-market/SKILL.md) for scoring which cultivars sell and which ones breeders use.
- [tailor-poster](.agents/skills/tailor-poster/SKILL.md) for making or refreshing the poster for one store, grower or research facility.
- [update-poster](.agents/skills/update-poster/SKILL.md) for changing printed content, placement or links.
- [build-poster](.agents/skills/build-poster/SKILL.md) for building, inspecting or refreshing print files.

## Shared rules

- Treat the user's background files in `docs/` as leads. Preserve their contents and paths and keep them out of citations. Verify claims against a qualifying source you opened, record what you read, and date present-day claims.
- Keep IDs stable. Before editing tables, read the [editing rules](docs/data-dictionary.md#editing-rules). Generate `build/`, `poster/`, `data/reference/` and `docs/bibliography.md` from their inputs.
- Keep coverage descriptive and centered on the plant, its cultivation and uses. The project gives no medical, legal or growing advice.
- Keep facility files and identities private. Never commit or publish them or include facility names in shared tables, docs, commits or pull requests. Keep other private notes in `scratch/`.
- Prefer direct APIs, connectors or command-line tools. Ask before using desktop apps or screen control unless the user already requested it.
- Preserve unrelated changes. Follow [CONTRIBUTING](CONTRIBUTING.md) for branches and releases. Use a feature branch for commits and ask before committing to `main`, pushing or publishing.
