---
name: build-poster
description: Build or inspect a Cannabis Through Time PDF, compare sheet sizes, check committed files or regenerate tracked print assets and exports.
---

# Build the poster

Run commands from the repository root. Use the [README](../../../README.md#build-details) for Python, fonts and [offline setup](../../../README.md#build-offline) when needed.

- **Check committed files.** Run `make check` to verify the release manifest, print files and bibliography without rendering or poster fonts. Use `make test` for release and market-rule regressions. On a fresh checkout these commands may install Python dependencies. For a read-only check, use `PYTHONDONTWRITEBYTECODE=1 make check PYTHON=/path/to/venv/bin/python` or check a temporary copy.
- **Build a proof.** Run `make` for the default sheet, `make SIZE=32x24` for the smaller sheet or `make sizes` for both. Read any validation error and correct its source only if edits are in scope. Inspect the preview and important PDF regions at print size for clipping, legibility and ambiguous routes. Deliver the absolute PDF path, sheet size, 100% print scale and any draft warnings.
- **Refresh tracked outputs.** When in scope, run `make release` at the default size, then `make check`. Review changes in `poster/`, `data/reference/` and `docs/bibliography.md`. For a tagged edition, follow [CONTRIBUTING](../../../CONTRIBUTING.md#print-releases) and resolve all displayed drafts. Ask before pushing or publishing.
