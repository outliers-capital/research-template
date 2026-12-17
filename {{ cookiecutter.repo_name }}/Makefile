#################################################################################
# GLOBALS                                                                       #
#################################################################################

MODULE_NAME = {{ cookiecutter.module_name }}
PYTHON_VERSION = 3.11

# The recipes below use bash features that the default shell on Linux may lack
SHELL := /bin/bash

#################################################################################
# COMMANDS                                                                      #
#################################################################################

## Create the virtual environment
.PHONY: create_environment
create_environment:
	uv venv --python $(PYTHON_VERSION)
	@echo ">>> New uv virtual environment created. Activate with:"
	@echo ">>> source ./.venv/bin/activate"

# features-research, if the project uses it, compiles against the installed quant: it needs a
# sync of its own, after quant's, and a rebuild whenever quant changes.

## Install Python dependencies (builds quant from source)
.PHONY: requirements
requirements:
	uv sync --no-install-package quant --no-install-package features-research
	uv sync --no-install-package features-research
	uv sync --reinstall-package features-research

## Rebuild quant (after a git pull touching cpp/, or after adding/moving modules)
.PHONY: rebuild_quant
rebuild_quant:
	uv sync --reinstall-package quant --no-install-package features-research
	uv sync --reinstall-package features-research

## Delete all compiled Python files
.PHONY: clean
clean:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete

## Lint using ruff (use `make format` to do formatting)
.PHONY: lint
lint:
	uv run ruff format --check
	uv run ruff check

## Format source code with ruff
.PHONY: format
format:
	uv run ruff check --fix
	uv run ruff format

## Run tests
.PHONY: test
test:
	uv run pytest

#################################################################################
# STUDIES AND EXPERIMENTS                                                       #
#################################################################################

# Sets $$study to STUDY or, when it is empty, to the only study there is
define find_study
studies=$$(find studies -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sed 's|.*/||' | sort); \
if [ -z "$$studies" ]; then echo "No studies yet. Create one with: make study NAME=short-name" >&2; exit 1; fi; \
study="$(STUDY)"; \
if [ -z "$$study" ] && [ "$$(echo "$$studies" | wc -l)" -eq 1 ]; then study="$$studies"; fi; \
if [ -z "$$study" ]; then printf 'Choose a study with STUDY=name:\n%s\n' "$$studies" >&2; exit 1; fi; \
if ! echo "$$studies" | grep -qxF -- "$$study"; then \
	printf 'There is no study "%s". Studies:\n%s\n' "$$study" "$$studies" >&2; exit 1; \
fi
endef

## New study from templates/study: make study NAME=short-name
.PHONY: study
study:
	@name="$(NAME)"; dir="studies/$$name"; module="$(MODULE_NAME)/$${name//-/_}.py"; \
	if ! [[ "$$name" =~ ^[a-z][a-z0-9]*(-[a-z0-9]+)*$$ ]]; then \
		echo "Usage: make study NAME=short-name (lowercase letters, digits and hyphens)" >&2; exit 1; \
	fi; \
	if [ -e "$$dir" ]; then echo "$$dir already exists" >&2; exit 1; fi; \
	if [ -e "$$module" ]; then echo "Choose another name: $$module already exists" >&2; exit 1; fi; \
	if git check-ignore -q "$$dir/" 2>/dev/null; then \
		echo "Choose another name: git ignores $$dir" >&2; exit 1; \
	fi; \
	cp -R templates/study "$$dir" && echo "Created $$dir" && \
	echo "Next: fill in the title of $$dir/IDEA.md and add the study to the index in README.md"

## New experiment from templates/experiment: make experiment STUDY=name NAME=short-name
.PHONY: experiment
experiment:
	@if ! [[ "$(NAME)" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$$ ]]; then \
		echo "Usage: make experiment STUDY=name NAME=short-name" >&2; exit 1; \
	fi; \
	$(find_study); \
	experiments="studies/$$study/experiments"; mkdir -p "$$experiments"; \
	last=$$(ls "$$experiments" | grep -E '^[0-9]{3}-' | sort | tail -1 | cut -c1-3); \
	next=$$(printf '%03d' $$((10#$${last:-0} + 1))); \
	dir="$$experiments/$$next-$(NAME)"; \
	if git check-ignore -q "$$dir/" 2>/dev/null; then \
		echo "Choose another name: git ignores $$dir" >&2; exit 1; \
	fi; \
	cp -R templates/experiment "$$dir" && echo "Created $$dir"

## Run an experiment by number or folder name: make run STUDY=name E=003
.PHONY: run
run:
	@if [ -z "$(E)" ]; then echo "Usage: make run STUDY=name E=003" >&2; exit 1; fi; \
	$(find_study); \
	experiments="studies/$$study/experiments"; \
	if [ -f "$$experiments/$(E)/run.py" ]; then set -- "$$experiments/$(E)/run.py"; \
	elif [[ "$(E)" =~ ^[0-9]+$$ ]]; then set -- "$$experiments/$(E)"-*/run.py; \
	else set --; fi; \
	if [ ! -f "$$1" ]; then echo "No experiment in $$study matches $(E)" >&2; exit 1; fi; \
	if [ "$$#" -ne 1 ]; then \
		echo "Several experiments in $$study match $(E). Pass the full folder name as E:" >&2; \
		printf '%s\n' "$$@" >&2; exit 1; \
	fi; \
	uv run python "$$1"

#################################################################################
# Self Documenting Commands                                                     #
#################################################################################

.DEFAULT_GOAL := help

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n'.join([line for line in sys.stdin]); \
matches = re.findall(r'\n## (.*)\n[\s\S]+?\n([a-zA-Z_-]+):', lines); \
print('Available rules:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

help:
	@python3 -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)
