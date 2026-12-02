#################################################################################
# GLOBALS                                                                       #
#################################################################################

PROJECT_NAME = {{ cookiecutter.repo_name }}
PYTHON_VERSION = 3.11

#################################################################################
# COMMANDS                                                                      #
#################################################################################

## Create the virtual environment
.PHONY: create_environment
create_environment:
	uv venv --python $(PYTHON_VERSION)
	@echo ">>> New uv virtual environment created. Activate with:"
	@echo ">>> source ./.venv/bin/activate"

## Install Python dependencies (builds ../quant from source)
.PHONY: requirements
requirements:
	uv sync --no-install-package quant
	uv sync

## Rebuild ../quant (after a git pull touching cpp/, or after adding/moving modules)
.PHONY: rebuild_quant
rebuild_quant:
	uv sync --reinstall-package quant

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
# EXPERIMENTS                                                                   #
#################################################################################

## New experiment from experiments/_template: make experiment NAME=short-name
.PHONY: experiment
experiment:
	@test -n "$(NAME)" || { echo "Usage: make experiment NAME=short-name"; exit 1; }
	@last=$$(ls experiments | grep -E '^[0-9]{3}-' | sort | tail -1 | cut -c1-3); \
	next=$$(printf '%03d' $$((10#$${last:-0} + 1))); \
	dir="experiments/$$next-$(NAME)"; \
	cp -R experiments/_template "$$dir" && echo "Created $$dir"

## Run an experiment by number: make run E=003
.PHONY: run
run:
	@test -n "$(E)" || { echo "Usage: make run E=003"; exit 1; }
	@set -- experiments/$(E)-*/run.py; \
	if [ "$$#" -ne 1 ] || [ ! -f "$$1" ]; then echo "No single experiment matches $(E)"; exit 1; fi; \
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
