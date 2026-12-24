---
name: search-old-texts
description: Search historical texts in any language (Arabic, Syriac, Sanskrit, Chinese, Ge'ez, Old English and others) for cannabis or hemp. Use when the user asks whether something was known earlier, questions an empty stretch of the timeline, names a language, region or medical tradition to search, or asks for a word history. Use add-research for modern studies and update-poster to chart a find.
argument-hint: "[language, region, period or word]"
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Bash(make research)
---

# Search old texts

Request: $ARGUMENTS

Read `.agents/skills/search-old-texts/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- For a wide search, use one helper per language family, with a shared brief. Run the independent check as a separate helper that is told not to read the reports.
- Save long reports in `scratch/`, which Git ignores. Move lasting lessons into `docs/historical-texts.md`.
- Send nothing about the user or project to outside sites. If a site refuses automated access, use another source.
