.DEFAULT_GOAL := poster

BOOTSTRAP_PYTHON ?= python3
CODEX ?= codex
CLAUDE ?= claude
# Sheet for one build, such as SIZE=48x32. Empty uses DEFAULT_SIZE in src/content.py.
SIZE ?=
# For make facility: a folder name, the kind of place and where its menu is. See docs/facilities.md.
NAME ?=
KIND ?=
MENU ?=
export POSTER_SIZE := $(SIZE)

.PHONY: help poster sizes check test release research scores facility facilities facility-check facility-status codex claude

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
	@printf '%s\n' 'make           Build and verify the poster in build/, then any facility posters' \
	               'make sizes     Build both sheet sizes in build/32x24/ and build/48x32/' \
	               'make check     Verify committed tables and print files without fonts' \
	               'make test      Run regression tests without poster fonts' \
	               'make release   Refresh the checked-in poster and reference TSVs, then any facility posters' \
	               'make research  List unregistered background files and rank the candidate queue' \
	               'make scores    Score which cultivars sell and which ones breeders use' \
	               'make facility  Make or update one facility'"'"'s poster: NAME=river-road-growers' \
	               'make facilities  Rebuild every facility poster' \
	               'make facility-check  Verify the finished facility posters' \
	               'make facility-status  List menus due for a reading and names still to match' \
	               'make codex     Open this checkout in the macOS Codex app' \
	               'make claude    Start Claude Code in this checkout'

poster: $(POSTER_DEPS)
	"$(PYTHON)" src/poster.py
	"$(PYTHON)" scripts/export_tables.py
	@"$(PYTHON)" scripts/facilities.py follow

sizes: $(POSTER_DEPS)
	@for size in 32x24 48x32; do \
		export POSTER_SIZE=$$size POSTER_OUTPUT_DIR=build/$$size; echo "$$size:"; \
		"$(PYTHON)" src/poster.py && "$(PYTHON)" scripts/export_tables.py || exit 1; \
	done

check: $(POSTER_DEPS)
	POSTER_SIZE= "$(PYTHON)" scripts/check_poster.py

test: $(POSTER_DEPS)
	POSTER_SIZE= "$(PYTHON)" -m unittest discover -s tests

release: $(POSTER_DEPS)
	"$(PYTHON)" scripts/release_poster.py

# Needs only the standard library.
research:
	@"$(BOOTSTRAP_PYTHON)" scripts/bibliography.py
	@"$(BOOTSTRAP_PYTHON)" scripts/research_queue.py

scores:
	@"$(BOOTSTRAP_PYTHON)" scripts/market_scores.py

facility: $(POSTER_DEPS)
	@"$(PYTHON)" scripts/facilities.py make "$(NAME)" --kind "$(KIND)" --menu "$(MENU)"

facilities: $(POSTER_DEPS)
	@"$(PYTHON)" scripts/facilities.py all

facility-check: $(POSTER_DEPS)
	@"$(PYTHON)" scripts/facilities.py check

facility-status: $(POSTER_DEPS)
	@"$(PYTHON)" scripts/facilities.py status

codex:
	"$(CODEX)" app "$$(pwd -P)"

claude:
	"$(CLAUDE)"
