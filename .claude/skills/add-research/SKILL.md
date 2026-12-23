---
name: add-research
description: Take in, check and rank research for Cannabis Through Time. Use when the user adds background files to docs/, shares a paper or link, asks for a fact check or critique, asks what to research next, or wants leads found on a topic. Use update-poster to put something on the chart.
argument-hint: "[file, link, claim or topic]"
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Bash(make research)
---

# Add research

Request: $ARGUMENTS

Read `.agents/skills/add-research/SKILL.md` and follow its steps. It is the shared version for all assistants.

For Claude:

- With no request given, run `make research` and work through unregistered files first, then the top of the queue.
- Open the source page itself before marking anything `verified`. Search summaries, including a subagent's, only support `Secondary`.
- Use a PubMed or similar connector if one is available for journal papers, and record the DOI as the locator.
- For several independent checks, search in parallel. For a long background file, read all of it before scoring.
