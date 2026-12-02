# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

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

Paths and read/write helpers live in `{{ cookiecutter.module_name }}/config.py` and
`{{ cookiecutter.module_name }}/dataset.py`.

## Project Organization

```text
├── Makefile           <- Convenience commands (`make requirements`, `make test`, ...)
├── README.md
├── data
│   ├── intermediate   <- Intermediate data that has been transformed.
│   └── processed      <- The final, canonical data sets for modeling.
├── models             <- Trained and serialized models, predictions, or model summaries
├── notebooks          <- Jupyter notebooks. Naming convention: a number (for ordering),
│                         the creator's initials, and a short `-` delimited description,
│                         e.g. `1.0-jac-initial-echoes-exploration`.
├── pyproject.toml     <- Dependencies, uv sources and ruff configuration
├── references         <- manuals, explanatory materials, sources of inspiration.
├── reports            <- Generated analysis as HTML, PDF, etc.
│   └── figures        <- Generated graphics and figures to be used in reporting
├── tests
└── {{ cookiecutter.module_name }}
    ├── __init__.py
    ├── config.py      <- Paths and configuration
    └── dataset.py     <- Raw cache and intermediate/processed data I/O
```
