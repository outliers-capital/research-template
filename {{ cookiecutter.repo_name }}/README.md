# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

**Status:** exploring. Keep this line current; point it at the latest relevant `LOG.md` entry.

## Start here

1. `IDEA.md`: what we expect, and what would prove it wrong
2. `METHOD.md`: how we work (one page)
3. `GLOSSARY.md`: keep it open while reading
4. `LOG.md`: how we got here; the latest entries are at the bottom
5. `ARCHIVE.md`: what we tried and dropped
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

Put your `MONGODB_URI` in `.env` (ask the team lead; the file is git-ignored). After a `git pull`
in `quant` that touches `cpp/`, or after adding or moving modules there, run `make rebuild_quant`.

Other sibling repos (`features`, `oracle`, ...) are listed, commented out, in `pyproject.toml`.

## Data

All data is git-ignored.

- **raw:** `~/Documents/Outliers/data/{{ cookiecutter.repo_name }}` (outside the repo; override the root with `OUTLIERS_DATA_DIR`)
- **intermediate:** `data/intermediate`
- **processed:** `data/processed`

Experiment outputs live next to the raw data, in
`~/Documents/Outliers/data/{{ cookiecutter.repo_name }}/experiments`.

Paths and read/write helpers live in `{{ cookiecutter.module_name }}/config.py` and
`{{ cookiecutter.module_name }}/dataset.py`.

## Experiments

```bash
make experiment NAME=five-minute-bars   # copies experiments/_template to experiments/NNN-five-minute-bars
make run E=003                          # runs experiments/003-*/run.py
```

Each experiment has a `run.py` whose docstring states its question and starts with
`Explore:` or `Test:`, a `config.toml`, and a `reports/` folder for the small figures and
tables cited in `LOG.md` or `IDEA.md`. Each run writes `outputs/run.json` (commit, config).
Heavy outputs go to `outputs/`, a git-ignored link to
`~/Documents/Outliers/data/{{ cookiecutter.repo_name }}/experiments/NNN-name`.

Experiments import from `{{ cookiecutter.module_name }}`, never from each other: code used by
a second experiment moves into the package.

## Project Organization

```text
├── IDEA.md            <- Hypothesis, definitions, splits, verdict, references
├── LOG.md             <- Human-only, append-only research log
├── METHOD.md          <- How we work
├── GLOSSARY.md        <- Terms specific to this idea
├── ARCHIVE.md         <- Dropped directions and why
├── CLAUDE.md          <- Rules for AI agents (.claude/settings.json enforces the LOG rule)
├── Makefile           <- `make requirements`, `make experiment`, `make run`, `make test`, ...
├── pyproject.toml     <- Dependencies, uv sources and ruff configuration
├── data               <- Shared intermediate and processed data (git-ignored)
├── experiments
│   ├── _template      <- Copied by `make experiment`
│   └── NNN-name
│       ├── run.py
│       ├── config.toml
│       ├── reports    <- Small figures and tables (tracked)
│       └── outputs    <- Link to heavy outputs outside the repo (git-ignored)
├── tests
└── {{ cookiecutter.module_name }}
    ├── config.py      <- Paths and configuration
    ├── dataset.py     <- Raw cache and intermediate/processed data I/O
    └── experiment.py  <- Experiment paths, config and run records
```
