# Cannabis Through Time

A poster that traces how cannabis evolved, how people domesticated and spread it, and how it is grown and used today. Start with something familiar, such as a store label or a law, and follow the lines back.

**What it covers.** Nine lanes run from wild origins to law and trade, with cultivar pedigrees at the center and nine lineage cards below. Choices about today's cultivars draw on a December 2026 survey of store menus, seed catalogs, sales rankings and variety lists.

**How sure it is.** Each date carries a letter for the kind of evidence behind it, and line styles separate documented descent from what growers and sellers report. Disputed dates and parents are shown as disputed.

**Status.** Print editions are out, and the poster is still growing. The [changelog](CHANGELOG.md) lists what changed in each one.

[Latest print edition](https://github.com/rgoerwit/cannabis-through-time/releases/latest) · [Current poster (PDF)](poster/cannabis-through-time.pdf) · [Image preview](poster/preview.png)

## Quick start on a Mac

1. Open **Terminal** and install Apple's tools if you don't have them.

   ```sh
   xcode-select --install
   ```

2. Get the project if you don't have it. On its [GitHub page](https://github.com/rgoerwit/cannabis-through-time), choose **Code**, then **Download ZIP**, and unzip it.
3. Go to the project's folder. Type `cd` and a space, drag the folder from Finder into the Terminal window, and press Return.
4. Build the poster and open it. The first run downloads a few Python packages.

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

Each workflow is a skill. Ask in plain words, or name the skill:

| Skill | Something to ask |
| --- | --- |
| `add-research` | "I added two files to docs. Register them, critique them and tell me what's worth checking." |
| `search-old-texts` | "Was hemp mentioned in Persian medical books before 1500?" |
| `score-market` | "Which cultivars sell best now, and which do breeders build on?" |
| `update-poster` | "Add the candidates that held up, and shorten the note on this card." |
| `tailor-poster` | "Make a poster for this store. Here is its menu page." |
| `build-poster` | "Build the poster and show me the PDF." |

For a chat that cannot see this folder, attach the PDF and [the reconstruction guide](docs/reconstruction.md).

## How material reaches the poster

1. Drop background files into `docs/`. They are leads, and they may be wrong.
2. Run `make research` to see what is unregistered and which questions rank highest.
3. Check the best leads against original sources.
4. Add what holds up to the tables, choose a place for it, and build. Record competing answers instead of picking one without evidence.
5. Run `make release` to refresh the checked-in poster, then `make check test`.

[The research process](docs/research-intake.md) · [Adding to the chart, step by step](docs/architecture.md#add-an-entry-step-by-step) · [Sharing a change](CONTRIBUTING.md)

## Build a facility- or business-specific version

You can build the poster around the plants a store stocks, a grower raises or a lab studies. The facts stay the same. What changes is which cultivars appear and where. Treat it as a teaching aid: leave out prices, brands and promotion.

**With an assistant.** Open this folder in [Claude or Codex](#work-with-an-ai-assistant) and say, "Make a poster for this store. Here is its menu page." It reads the menu and does the rest.

**On your own.** You need a list of plant names and about five minutes. If you haven't built the main poster yet, do the [quick start](#quick-start-on-a-mac) first. Type these commands in the same Terminal window.

1. **Start it.** Make up a short name, with hyphens and no spaces. It's only for you and isn't printed on the poster.

   ```sh
   make facility NAME=river-road-growers
   ```

2. **Add the plants.** This opens an empty list. Paste in the names, one on each line, and save.

   ```sh
   open -e facilities/river-road-growers/menu.txt
   ```

   ```text
   Blue Dream
   Gushers
   Purple Octain
   Mystery Kush
   ```

3. **Draw it.** Run the first command again. It takes up to a minute, and ends like this:

   ```text
   Your poster is ready.
     Starred on the poster (2): Blue Dream, Gushers
     Purple Octain: did you mean Purple Octane? If it's the same plant, use our spelling in menu.txt.
     Not in our records (1): Mystery Kush
   ```

4. **Look at it.** The last line it prints is the command that opens your PDF.

To change the list, repeat steps 2 and 3. A `report.txt` beside the poster explains what was added, moved aside or left out. It's normal for some names not to be in our records, because many are new or are house names. The poster works without them.

Your posters are redrawn whenever you rebuild the main one, and Git ignores `facilities/`, so they stay on your computer. [Grower and lab versions, the title line, sheet size and missing plants](docs/facilities.md)

## Commands

| Command | What it does |
| --- | --- |
| `make` | Builds and verifies the poster in `build/`, then redraws any facility posters |
| `make sizes` | Builds the 48 × 32 wall proof and the 32 × 24 preview |
| `make research` | Validates the tables, updates the bibliography, then lists new files, ranked leads, drafts and gaps in the family tree |
| `make facility NAME=…` | Makes or updates one [facility poster](docs/facilities.md) |
| `make facilities` | Redraws every facility poster |
| `make facility-check` | Verifies the finished facility posters. `make check` covers only the main one |
| `make facility-status` | Lists menus due for another look and names still to match |
| `make scores` | Scores which cultivars sell and which ones breeders use |
| `make release` | Stages a fresh default-size build and refreshes the tracked assets, reference tables and release manifest |
| `make check` | Verifies the release manifest, tables, PDF and SVG without poster fonts |
| `make test` | Runs the regression tests without poster fonts |
| `make codex`, `make claude` | Opens this folder in an AI assistant |
| `make help` | Lists these commands |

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
| [docs/bibliography.md](docs/bibliography.md) | Sources in tiers 1–4 with their addresses and read status, generated from the tables |
| [docs/market-scoring.md](docs/market-scoring.md) | How cultivars are scored for sales and for breeding |
| [docs/historical-texts.md](docs/historical-texts.md) | How to search old writing in many languages, and what has been searched |
| [docs/editorial-roadmap.md](docs/editorial-roadmap.md) | Layout and research priorities |
| [docs/background-corrections.md](docs/background-corrections.md) | Errors found in the background PDF |
| [docs/facilities.md](docs/facilities.md) | Posters for a particular store, grower or lab |
| [docs/macos-shell.md](docs/macos-shell.md) | Shell habits that avoid macOS and zsh errors |
| Other files in [docs/](docs/) | Background notes, not vetted and never cited |
| [src/](src/) | `content.py` checks the tables, `poster.py` draws, `map_routing.py` finds paths for the arrows, `lineage_audit.py` compares the drawing with the tables |
| [scripts/](scripts/) | Exports, releases, checks, the bibliography, the research queue and market scores |
| [tests/](tests/) | Regression tests for releases, market rules and arrow paths |
| [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) | Rules and skills for AI assistants |
| [poster/](poster/) | The checked-in PDF, SVG, preview and release manifest |
| [.github/](.github/) | Issue forms, pull request template and automated checks |
| [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) | Branches, print releases and release history |
| [LICENSE](LICENSE), [LICENSES/](LICENSES/) | MIT for code, CC BY 4.0 for the poster and content |
| `facilities/`, `scratch/`, `build/` | Local work. Git ignores the contents. |

## Build details

The build needs Python 3.9 or newer with `venv`. It creates `.venv/` in this folder and reinstalls packages when `requirements.txt` changes. Use `make BOOTSTRAP_PYTHON=/path/to/python3` on a fresh copy to choose another Python, or `make PYTHON=/path/to/venv/bin/python` to use an environment you already have.

The layout uses Arial, Arial Bold, Arial Narrow Bold and Georgia from the macOS supplemental fonts. Elsewhere, set `POSTER_FONT_DIR` to a folder with `Arial.ttf`, `Arial Bold.ttf`, `Arial Narrow Bold.ttf` and `Georgia.ttf`.

Print at **100%** or **Actual Size** on the matching sheet. The line under the title identifies the exact artwork: a print edition's tag, or a code for a working proof.

### Choose a sheet size

The same tables fill both sheets. Use 48 × 32 for a wall print and 32 × 24 for a compact preview. Some pedigree text falls below 6 points at the smaller size.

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
