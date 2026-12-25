---
name: score-market
description: Work out which cannabis cultivars and families sell best and which ones breeders build on, then propose what the poster should chart. Use when the user asks about best sellers, popularity, market share or influential parents, wants the market survey refreshed, or asks which cultivars deserve space. Use update-poster to make approved chart changes.
argument-hint: "[cultivar, family, region or 'refresh']"
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Bash(make research), Bash(make scores)
---

# Score the market

Request: $ARGUMENTS

Read `.agents/skills/score-market/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- Read ranking pages directly or through a fetching helper. Search summaries do not support a survey row.
- If a site refuses automated access, use another source.
- New `Sales`, `Orders`, `Store menu` or `Seed catalog` rows can add a green sale dot at the next build. Name those plants in the proposal.
