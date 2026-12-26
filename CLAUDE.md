@AGENTS.md

## Claude Code

The import above is the shared guidance. Other docs are listed there by path so they load only when needed. Don't turn those paths into `@` imports.

- Use the project skills `/add-research`, `/search-old-texts`, `/score-market`, `/tailor-poster`, `/update-poster` and `/build-poster`. Each wraps the shared steps in `.agents/skills/`. Change steps there, not in `.claude/skills/`.
- Table-editing rules load from `.claude/rules/` when you work in `data/`.
- After a build, open `build/preview.png` with Read and look at it.
- `.claude/settings.json` blocks hand edits to generated files. If one is refused, edit the source table.
