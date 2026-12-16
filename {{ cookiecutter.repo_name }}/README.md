# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Studies

One row per study. Keep it current; details are in each study's `IDEA.md`, under "Where it
stands".

| Study | Question | Status | Exploration period | Test period |
|-------|----------|--------|--------------------|-------------|

<!--
| [momentum](studies/momentum/IDEA.md) | Does the first bar predict the rest of the day? | exploring | 2024-01 to 2025-06 | 2025-07 to 2025-12 |
-->

## Start here

1. `METHOD.md`: how we do research
2. `studies/`: one folder per question. Each one has:
   - `IDEA.md`: hypothesis, definitions, data splits, where it stands, references
   - `LOG.md`: the researcher's notebook, written by humans only
   - `experiments/`: code and reports, by number
3. `GLOSSARY.md`: project-specific terms
4. `ARCHIVE.md`: directions that were dropped, and why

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

To use `features` too, see the commented lines in `pyproject.toml`.

## Data

All data is git-ignored.

- **raw:** `~/Documents/Outliers/data/{{ cookiecutter.repo_name }}` (outside the repo; override the root with `OUTLIERS_DATA_DIR`)
- **intermediate:** `data/intermediate`
- **processed:** `data/processed`

## Studies and experiments

```bash
make study NAME=momentum                              # creates studies/momentum
make experiment STUDY=momentum NAME=five-minute-bars  # creates .../experiments/001-five-minute-bars
make run STUDY=momentum E=001                         # runs .../experiments/001-*/run.py
```

`STUDY` can be left out while there is only one study.

See `METHOD.md` for the conventions.

## Code layout

```text
├── CLAUDE.md          <- Rules for AI agents
├── Makefile           <- Run `make` to list the commands
├── pyproject.toml     <- Dependencies and ruff configuration
├── data/
├── studies/
│   └── <study>/
│       ├── IDEA.md
│       ├── LOG.md
│       └── experiments/
│           └── NNN-name/
│               ├── run.py
│               ├── config.toml
│               ├── reports/
│               └── outputs/
├── templates/         <- Copied by `make study` and `make experiment`
├── tests/
└── {{ cookiecutter.module_name }}/
    ├── config.py      <- Paths and configuration
    ├── dataset.py     <- Data I/O
    └── experiment.py  <- Experiment paths, config and run records
```
