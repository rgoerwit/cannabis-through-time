---
name: build-poster
description: Build, check, print or refresh the Cannabis Through Time poster from this checkout. Use for requests to make the PDF, set up the Mac build, verify the files, or regenerate the published artwork and reference tables after a chart edit.
---

# Build the poster

Run commands from the repository root.

1. Check the setup: Make, Python 3.9 or newer with `venv`, and the four fonts in [README build details](../../../README.md#build-details). On a Mac without Apple's Command Line Tools, guide the user through `xcode-select --install`.
2. Run `make`. The first run creates `.venv/` and downloads packages from `requirements.txt`. If the sandbox blocks the download, explain the prompt or use the [offline steps](../../../README.md#build-offline).
3. If the build stops, read the message. It names the row or card at fault. Fix the table instead of loosening the check.
4. Look at `build/preview.png`, then inspect changed regions of the PDF at full size. Look for small or clipped text, routes that are hard to follow, and letters that do not match.
5. For a print, give the absolute path to `build/cannabis-through-time.pdf` and the command `open build/cannabis-through-time.pdf`. Print at 100% on the matching sheet, 32 × 24 inches unless the user chose 48 × 32. Use `make sizes` to compare the two. Mention any draft entries, which show a small open circle.
6. To update the checked-in files, run `make release` on a feature branch, then `make check`. Review the diff in `poster/` and `data/reference/`.
7. For a tagged print edition, follow [the release steps](../../../CONTRIBUTING.md#print-releases). The build refuses a print edition with draft entries on the map.
