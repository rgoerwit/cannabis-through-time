---
name: build-poster
description: Build or inspect a Cannabis Through Time PDF, compare sheet sizes, check committed files or regenerate tracked print assets and exports.
---

# Build the poster

Run commands from the repository root. Use the [README](../../../README.md#build-details) for Python, fonts and [offline setup](../../../README.md#build-offline) when needed.

- **Check committed files.** Run `make check` for validation without rendering or poster fonts. On a fresh checkout it may install Python dependencies. For a read-only review, use `PYTHONDONTWRITEBYTECODE=1 make check PYTHON=/path/to/venv/bin/python` or run the check in a temporary copy. When auditing release freshness, also compare a clean build and complete reference export against the tracked files.
- **Build a proof.** Run `make` for the default sheet, `make SIZE=32x24` for the smaller sheet or `make sizes` for both. Read any validation error and correct its source only if edits are in scope. Inspect the preview and important PDF regions at print size for clipping, legibility and ambiguous routes. Deliver the absolute PDF path, sheet size, 100% print scale and any draft warnings.
- **Refresh tracked outputs.** When in scope, run `make release` at the default size, then `make check`. Review changes in `poster/`, `data/reference/` and `docs/bibliography.md`. For a tagged edition, follow [CONTRIBUTING](../../../CONTRIBUTING.md#print-releases) and resolve all displayed drafts. Ask before pushing or publishing.
