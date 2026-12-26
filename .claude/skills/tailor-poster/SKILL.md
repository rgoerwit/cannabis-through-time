---
name: tailor-poster
description: Make or refresh a version of the Cannabis Through Time poster for a particular store, dispensary, grow facility or research lab, built around the plants it stocks, grows or studies. Use when the user names a facility or business for a custom poster, asks to refresh the custom posters or their menus, or asks which menus are due for another look. Use update-poster for changes to the main poster.
argument-hint: "[facility name, website, or 'refresh']"
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Bash(make research), Bash(make facility-status)
---

# Tailor the poster to a facility

Request: $ARGUMENTS

Read `.agents/skills/tailor-poster/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- Read menu pages directly or through a fetching helper. A search summary is a lead and does not support a `focus.tsv` row.
- After a build, open `facilities/<name>/poster/preview.png` with Read and look at it.
- Don't contact a facility or publish its poster unless the user asks.
