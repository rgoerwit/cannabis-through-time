.DEFAULT_GOAL := poster

BOOTSTRAP_PYTHON ?= python3
CODEX ?= codex
CLAUDE ?= claude
# Sheet for one build, such as SIZE=48x32. Empty uses DEFAULT_SIZE in src/content.py.
SIZE ?=
export POSTER_SIZE := $(SIZE)

.PHONY: help poster sizes check release research codex claude

# Use a project-local environment unless the caller provides an interpreter.
ifndef PYTHON
PYTHON := .venv/bin/python
POSTER_DEPS := .venv/.requirements-installed

.venv/bin/python:
	@"$(BOOTSTRAP_PYTHON)" -c 'import sys; sys.exit("The poster requires Python 3.9 or newer." if sys.version_info < (3, 9) else 0)'
	"$(BOOTSTRAP_PYTHON)" -m venv .venv

.venv/.requirements-installed: requirements.txt .venv/bin/python
	"$(PYTHON)" -m pip install --disable-pip-version-check -r requirements.txt
	touch "$@"
endif

help:
	@printf '%s\n' 'make           Build and verify the poster in build/' \
	               'make sizes     Build both sheet sizes in build/32x24/ and build/48x32/' \
	               'make check     Verify committed tables and print files without fonts' \
	               'make release   Refresh the checked-in poster and reference TSVs' \
	               'make research  List unregistered background files and rank the candidate queue' \
	               'make codex     Open this checkout in the macOS Codex app' \
	               'make claude    Start Claude Code in this checkout'

poster: $(POSTER_DEPS)
	"$(PYTHON)" src/poster.py
	"$(PYTHON)" scripts/export_tables.py

sizes: $(POSTER_DEPS)
	@for size in 32x24 48x32; do \
		export POSTER_SIZE=$$size POSTER_OUTPUT_DIR=build/$$size; echo "$$size:"; \
		"$(PYTHON)" src/poster.py && "$(PYTHON)" scripts/export_tables.py || exit 1; \
	done

check: $(POSTER_DEPS)
	"$(PYTHON)" scripts/check_poster.py

release: poster
	cp build/cannabis-through-time.pdf build/cannabis-through-time.svg poster/
	cp build/preview.png poster/
	mkdir -p data/reference
	rm -f data/reference/*.tsv
	cp build/tables/*.tsv data/reference/
	"$(PYTHON)" scripts/bibliography.py

# Needs only the standard library.
research:
	@"$(BOOTSTRAP_PYTHON)" scripts/bibliography.py
	@"$(BOOTSTRAP_PYTHON)" scripts/research_queue.py

codex:
	"$(CODEX)" app "$$(pwd -P)"

claude:
	"$(CLAUDE)"
