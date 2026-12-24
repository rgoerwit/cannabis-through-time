# Cannabis Through Time

A poster that traces how cannabis evolved, how people domesticated and spread it, and how it is grown and used today. Start with something familiar, such as a store label or a law, and follow the lines back.

**Status:** A working proof. It traces the plants on store shelves in December 2026 back to their landraces, beside the history of hemp, medicine, science and law. Most cultivar pedigrees come from breeders and sellers, and the poster marks them that way.

[Current proof (PDF)](poster/cannabis-through-time.pdf) · [Image preview](poster/preview.png)

## Quick start on a Mac

1. Open **Terminal** and install Apple's tools if you don't have them.

   ```sh
   xcode-select --install
   ```

2. Go to this folder. Type `cd` and a space, drag the folder from Finder into the Terminal window, and press Return.
3. Build the poster and open it. The first run downloads a few Python packages.

   ```sh
   make
   open build/cannabis-through-time.pdf
   ```

## Work with an AI assistant

The repo carries matching instructions for ChatGPT and Claude, so either one can pick up where the other stopped.

| | ChatGPT (Codex) | Claude Code |
| --- | --- | --- |
| Open this folder | `make codex`, or choose it in the desktop app | `make claude`, or run `claude` here |
| Reads first | [AGENTS.md](AGENTS.md) | [CLAUDE.md](CLAUDE.md), which includes AGENTS.md |
| Workflows | [.agents/skills/](.agents/skills/) | [.claude/skills/](.claude/skills/), which follow the same steps |

Things to ask:

- "I added two files to docs. Register them, critique them and tell me what's worth checking."
- "What should we research next?"
- "Verify the top three candidates and add the ones that hold up."
- "Build the poster and show me the PDF."

For a chat that cannot see this folder, attach the PDF and [the reconstruction guide](docs/reconstruction.md).

## How material reaches the poster

1. Drop background files into `docs/`. They are leads, and they may be wrong.
2. Run `make research` to see what is unregistered and which questions rank highest.
3. Check the best leads against original sources.
4. Add what holds up to the tables, choose a place for it, and build.

[The research process](docs/research-intake.md) · [Adding to the chart, step by step](docs/architecture.md#add-an-entry-step-by-step)

## Commands

| Command | What it does |
| --- | --- |
| `make` | Builds and verifies the poster in `build/` |
| `make sizes` | Builds both sheet sizes for comparison |
| `make research` | Validates the tables, updates the bibliography, then lists new files, ranked leads, drafts and gaps in the family tree |
| `make release` | Builds, then refreshes `poster/` and `data/reference/` |
| `make check` | Verifies the checked-in tables and print files without the fonts |

## Repository map

| Path | Purpose |
| --- | --- |
| [data/](data/) | The chart's content and research records, as tab-separated tables |
| [data/reference/](data/reference/) | Tables generated from the finished chart |
| [docs/architecture.md](docs/architecture.md) | What belongs on the poster and how a change becomes artwork |
| [docs/botany-guide.md](docs/botany-guide.md) | Stages from wild plant to present, traits, evidence and vocabulary |
| [docs/research-intake.md](docs/research-intake.md) | How material is found, checked and ranked |
| [docs/reconstruction.md](docs/reconstruction.md) | Time bands, turning points, lanes, line styles, lineage cards, the key, geometry and proof checks |
| [docs/data-dictionary.md](docs/data-dictionary.md) | Every table and field |
| [docs/bibliography.md](docs/bibliography.md) | Every source with its address and what was read, generated from the tables |
| [docs/macos-shell.md](docs/macos-shell.md) | Shell habits that avoid macOS and zsh errors |
| Other files in [docs/](docs/) | Background notes, not vetted |
| [src/](src/) | `content.py` checks the tables, `poster.py` draws, `lineage_audit.py` compares the two |
| [scripts/](scripts/) | Export, verification and the research queue |
| [poster/](poster/) | The checked-in PDF, SVG and preview |
| [.github/](.github/) | Issue forms, pull request template and automated checks |
| [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) | Branches, print releases, GitHub setup and release history |
| [LICENSE](LICENSE), [LICENSES/](LICENSES/) | MIT for code, CC BY 4.0 for the poster and content |
| `scratch/`, `build/` | Local work. Git ignores the contents. |

## Build details

The build needs Python 3.9 or newer with `venv`. It creates `.venv/` in this folder and reinstalls packages when `requirements.txt` changes. Use `make BOOTSTRAP_PYTHON=/path/to/python3` on a fresh copy to choose another Python, or `make PYTHON=/path/to/venv/bin/python` to use an environment you already have.

The layout uses Arial, Arial Bold, Arial Narrow Bold and Georgia from the macOS supplemental fonts. Elsewhere, set `POSTER_FONT_DIR` to a folder with `Arial.ttf`, `Arial Bold.ttf`, `Arial Narrow Bold.ttf` and `Georgia.ttf`.

Print at **100%** or **Actual Size** on the matching sheet. The code under the title identifies the exact artwork.

### Choose a sheet size

The same tables fill a 32 × 24 or a 48 × 32 inch sheet. The project uses 48 × 32, where the smallest names are easier to read. To try the smaller sheet:

- `make sizes` builds both, in `build/32x24/` and `build/48x32/`, so you can compare.
- `make SIZE=32x24` builds one in the smaller size.
- To switch for good, change `DEFAULT_SIZE` in [src/content.py](src/content.py) and run `make release`.

### Build offline

On a connected machine with the same system and Python version:

```sh
python3 -m venv .venv
.venv/bin/python -m pip download -r requirements.txt -d /path/to/wheelhouse
```

Copy that folder over, then build:

```sh
PIP_NO_INDEX=1 PIP_FIND_LINKS=/path/to/wheelhouse make
```

## About

The poster records history and botany. It is not medical, legal or growing advice.
