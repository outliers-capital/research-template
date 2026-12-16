# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

**Status:** exploring. Keep this line current; point it at the latest relevant `LOG.md` entry.

## Start here

1. `IDEA.md`: hypothesis, definitions, data splits, verdict, references
2. `METHOD.md`: how we do research
3. `GLOSSARY.md`: project-specific terms
4. `LOG.md`: decisions, results and ideas; append-only, written by humans only
5. `ARCHIVE.md`: directions that were dropped, and why
6. `experiments/`: the code behind each `LOG.md` entry, by number

## Setup

This project expects [`quant`](https://github.com/outliers-capital/quant) to be cloned **next to it**:

```text
repos/
├── quant/
└── {{ cookiecutter.repo_name }}/
```

`quant` is a C++ extension and needs a compiler (Xcode CLT / clang on macOS). Then:

```bash
make create_environment   # uv venv
make requirements         # builds ../quant from source, then installs everything
```

Put your `MONGODB_URI` in `.env` (ask the dev lead). After a `git pull`
in `quant` that touches `cpp/`, or after adding or moving modules there, run `make rebuild_quant`.

Other sibling repos (`features`, `oracle`, ...) are listed, commented out, in `pyproject.toml`.

## Data

All data is git-ignored.

- **raw:** `~/Documents/Outliers/data/{{ cookiecutter.repo_name }}` (outside the repo; override the root with `OUTLIERS_DATA_DIR`)
- **intermediate:** `data/intermediate`
- **processed:** `data/processed`

## Experiments

```bash
make experiment NAME=five-minute-bars   # creates experiments/NNN-five-minute-bars
make run E=003                          # runs experiments/003-*/run.py
```

See `METHOD.md` for the conventions.

## Code layout

```text
├── CLAUDE.md          <- Rules for AI agents
├── Makefile           <- Run `make` to list the commands
├── pyproject.toml     <- Dependencies and ruff configuration
├── data/
├── experiments/
│   ├── _template/     <- Copied by `make experiment`
│   └── NNN-name/
│       ├── run.py
│       ├── config.toml
│       ├── reports/
│       └── outputs/
├── tests/
└── {{ cookiecutter.module_name }}/
    ├── config.py      <- Paths and configuration
    ├── dataset.py     <- Data I/O
    └── experiment.py  <- Experiment paths, config and run records
```
