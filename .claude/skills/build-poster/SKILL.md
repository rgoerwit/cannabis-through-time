---
name: build-poster
description: Build, check, print or refresh the Cannabis Through Time poster from this checkout. Use for requests to make the PDF, set up the Mac build, verify the files, or regenerate the published artwork and reference tables after a chart edit.
argument-hint: "[print | sizes | check | release]"
allowed-tools: Read, Glob, Bash(make), Bash(make sizes), Bash(make check), Bash(make help), Bash(git status *), Bash(git diff *)
---

# Build the poster

Request: $ARGUMENTS

Read `.agents/skills/build-poster/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- Open `build/preview.png` with Read after each build. A build that finishes can still look wrong.
- `make release` overwrites the checked-in artwork, so run it only when the user wants those files refreshed.
