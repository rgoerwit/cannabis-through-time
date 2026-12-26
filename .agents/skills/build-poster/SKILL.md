---
name: build-poster
description: Build or inspect a Cannabis Through Time PDF, compare sheet sizes, check committed files or regenerate tracked print assets and exports.
---

# Build the poster

Run commands from the repository root. Choose the mode the request needs. Use the [README](../../../README.md#build-details) for Python, fonts and [offline setup](../../../README.md#build-offline), and the [macOS shell notes](../../../docs/macos-shell.md) for platform-specific troubleshooting.

- **Check committed files.** Run `make check` to verify the release manifest, print files and bibliography without rendering or poster fonts. Use `make test` for release and market-rule regressions. On a fresh checkout these commands may install Python dependencies. For a read-only check, use `PYTHONDONTWRITEBYTECODE=1 make check PYTHON=/path/to/venv/bin/python` or check a temporary copy.
- **Build a proof.** Run `make` for the 48 × 32 wall print, `make SIZE=32x24` for the compact preview or `make sizes` for both. Use both after layout changes. Open `build/preview.png` (or `build/<size>/preview.png` for `make sizes`) and inspect affected PDF regions at actual print size using the [proof checks](../../../docs/reconstruction.md#proof-checks). Deliver the absolute PDF path, sheet size, 100% print scale and any draft warnings.
- **Refresh tracked outputs.** When in scope, run `make release` at the default size, then `make check`. Review changes in `poster/`, `data/reference/` and `docs/bibliography.md`. Run `make check` before committing poster changes. For a tagged edition, follow [CONTRIBUTING](../../../CONTRIBUTING.md#print-releases) and resolve all displayed drafts. Ask before pushing or publishing.

`make` and `make release` also rebuild active facility posters, and only warn if one fails. `make facility-check` verifies them. `make sizes` builds only the two main proofs. Use [tailor-poster](../tailor-poster/SKILL.md) to work on a specific facility.
