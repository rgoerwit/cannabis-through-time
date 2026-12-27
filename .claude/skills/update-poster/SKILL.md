---
name: update-poster
description: Change what appears on the Cannabis Through Time chart, including new entries, removals, wording, dates, lanes, links, lineage cards, turning points and annotated print feedback. Use add-research for unverified material and build-poster to print the current chart.
argument-hint: "[what to change]"
allowed-tools: Read, Grep, Glob, Bash(make), Bash(make research), Bash(make check), Bash(git status *), Bash(git diff *)
---

# Update the poster

Request: $ARGUMENTS

Read `.agents/skills/update-poster/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- Check every tab when editing a TSV. A row with the wrong number of fields stops the build with its line number.
- After `make`, open `build/preview.png` with Read. Then crop the changed region from the PDF at full scale and look at that too. After `make sizes`, the two previews are `build/48x32/preview.png` and `build/32x24/preview.png`.
- If the user sent a photo of a marked-up print, list your reading of each mark before editing, and ask only about marks that could change the result.
