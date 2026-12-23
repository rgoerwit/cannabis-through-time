# Cannabis Through Time

One poster on how a wild plant became a crop, and how cannabis is grown and used now. It prints at 32 × 24 inches, or 48 × 32 if the chart outgrows that. All subject matter lives in `data/*.tsv`. The code in `src/` only checks and draws it.

## Skills

Skills live in `.agents/skills/`. Choose by task:

- `add-research`: new background files, papers, leads, fact checks, what to research next
- `update-poster`: anything added, moved, reworded or removed on the chart
- `build-poster`: render, check, print or refresh the released files

## Read before you act

Open only what the task needs.

| Before you | Read |
| --- | --- |
| Decide what belongs, or change the chart | `docs/architecture.md` |
| Judge botanical, domestication or growing claims | `docs/botany-guide.md` |
| Register, check or rank research | `docs/research-intake.md` |
| Edit a table in `data/` | `docs/data-dictionary.md` |
| Choose a lane, date style or link type | `docs/reconstruction.md` |
| Write shell commands on macOS | `docs/macos-shell.md` |
| Branch, open a pull request or tag a release | `CONTRIBUTING.md` |
| Help someone install or build | `README.md` |

## Rules

- The user's background files in `docs/` are unvetted leads. Never cite, edit, rename or delete them.
- Mark a claim `verified` only after opening a source that supports it. A search summary does not count.
- Keep genetic descent, documented influence, borrowed names and mere resemblance apart. Give each line of descent its strength: Strong, Reported or Disputed. A cultivar has at most two parents.
- Keep entry IDs stable.
- Never hand-edit `data/reference/`, `poster/` or `build/`. Change the table and run `make release`.
- Give present-day claims an as-of date. US cannabis law is contradictory. The 1937 act, the 2018 hemp definition and its 2025 amendment cover it, so don't try to untangle the rest.
- Keep the plant at the center. Law belongs where it changed growing, breeding or use.
- History, botany and horticulture only. No medical, legal or growing advice.
- Ask before committing to `main`, pushing or publishing. Keep private notes in `scratch/`.

## Check your work

Run `make research` after table edits (about a second), `make` after chart edits, and `make check` before a commit. Then give the user the absolute path to the PDF.
