# Plan: make the study the unit, and allow the template inside a strategy repo

Status: the four decisions below were agreed on 2026-12-16. Step 1 (studies, standalone) is implemented in `673f7e9`. Step 2 (embedding) is implemented; only the `LOG.md` hook check by hand is pending. Delete this file once the change is merged.

## Goal

1. A repo can hold many studies. A **study** is one question with its own hypothesis, splits, log and experiments.
2. The same layout works in two places: as its own repo (**standalone**), or as a folder inside a strategy repo (**embedded**).

Only `research-template` changes. Nothing is written to any strategy repo. Oracle is the first one we expect to use, so it is the example below.

## Decisions (agreed)

| # | Question | Decision | Rejected alternative |
|---|---|---|---|
| 1 | Where do studies go in a strategy repo? | `research/studies/<study>/`, the same as standalone | `research/<study>/`, as Oracle's branches do today. One level less, but studies sit next to `tests/`, `data/` and the package |
| 2 | Which documents belong to a study? | `IDEA.md` and `LOG.md` per study; `METHOD.md`, `GLOSSARY.md` and `ARCHIVE.md` shared | `ARCHIVE.md` per study too. Fewer merge conflicts, but no single place to see what was dropped |
| 3 | How often can test data be used? | Once per study (rule 2 of `METHOD.md`). `IDEA.md` names other studies that used the same periods | Once per repo. Stricter, but a strategy repo would soon have no test data left |
| 4 | Where does an embedded project's raw data go? | `~/Documents/Outliers/data/<strategy>`. For Oracle, new day folders sit beside its `raw/`, `reports/` and `studies/` | `data/<strategy>/raw` |

## Layout

Standalone, in `my-research/`. Embedded, the same tree goes in `<strategy>/research/`.

```text
├── README.md              <- Setup, plus the index of studies
├── METHOD.md
├── GLOSSARY.md
├── ARCHIVE.md
├── CLAUDE.md
├── Makefile
├── pyproject.toml         <- Own environment, separate from the strategy's build
├── data/                  <- Git-ignored
├── templates/
│   ├── study/             <- Copied by `make study`
│   └── experiment/        <- Copied by `make experiment`
├── studies/
│   └── max-exposure/
│       ├── IDEA.md
│       ├── LOG.md
│       └── experiments/
│           └── 001-name/  <- run.py, config.toml, reports/, outputs/
├── tests/
└── <package>/             <- Code shared by experiments
```

## Step 1: studies, standalone (done)

- The layout above, with `make study`, `make experiment` and `make run`. `STUDY` can be left out when there is only one study.
- `run.json` records the study. Changes to `reports/`, `outputs/` and `LOG.md` don't make a run dirty.
- The documents, the index of studies in `README.md`, and tests that run the generated code with stand-ins for `quant` and `uv`.

## Step 2: embedding

It works for any strategy repo that is cloned next to `quant` and has no `research/` at its root. `METHOD.md` is the same in both placements and needs no change.

### Placement and names

Cookiecutter gets one new question, `placement`: `standalone` (default) or `embedded`. The *slug* is `project_name` in lowercase with hyphens. Embedded, `project_name` is the strategy's name.

| | Standalone | Embedded | Embedded in Oracle |
|---|---|---|---|
| Folder | slug | `research` (editable when prompted) | `research/` |
| Package | slug with underscores | the same plus `_research` | `oracle_research` |
| `quant` | `../quant` | `../../quant` | `../../quant` |
| Raw data | `data/<slug>` | `data/<slug>` | `data/oracle` |

`placement` is asked before the folder name, with `standalone` first. The GitHub "Use this template" flow takes the first option, so it stays standalone.

Two hidden variables in `cookiecutter.json` keep conditions out of the code and config files: `__slug`, and `__repos`, the path to the folder that holds the repos (`..` or `../..`).

### Code changes

| File | Change |
|---|---|
| `cookiecutter.json` | `placement`, the hidden variables and the naming rules above |
| `config.py` | `QUANT_ROOT` uses `__repos`. `PROJECT_NAME`, the raw data folder, is the slug and no longer the folder name |
| `.env` | The raw data path in its comment uses the slug |
| `pyproject.toml` | The `quant` path and the commented `features-research` path use `__repos`. The comment "this repo is expected to live next to quant/" no longer assumes standalone |
| `experiment.py` | The dirty check below |
| `.gitignore` | The ignore rules below |
| `Makefile` | Comments say `quant`, not `../quant`. Delete `PROJECT_NAME`, which nothing uses |
| `tests/` (both levels) | The checks at the end |

**Dirty check.** Today it only looks inside the project folder, so `run.json` would say "clean" with strategy code modified. New rule: a run is dirty if any tracked file in the git repo changed, or if there are untracked files inside the project folder. `reports/`, `outputs/` and `LOG.md` still don't count.

- Untracked files elsewhere in the strategy repo are ignored; otherwise one stray file would make every run dirty. The cost is that a new source file not yet added to git isn't noticed.
- An uncommitted edit to any other tracked file, such as the strategy's docs or the index in `README.md`, does make the run dirty.

**Ignore rules.** The strategy's `.gitignore` also applies inside `research/`. Oracle's has `*.pdf`, which would hide PDF reports. The `outputs/` block of the research `.gitignore` becomes:

```gitignore
!/studies/*/experiments/*/reports/
!/studies/*/experiments/*/reports/**
!/studies/*/experiments/*/outputs/
/studies/*/experiments/*/outputs/*
!/studies/*/experiments/*/outputs/.gitkeep
!/studies/*/experiments/*/outputs/run.json
```

It stays above the general rules, so `.DS_Store` is still ignored. It also keeps reports and `run.json` tracked if the strategy ignores `*.html`, `reports/` or `outputs/`. With the last two, the empty folders in `templates/experiment/` aren't committed, which is harmless because a run creates them. Anything else, such as a strategy that ignores `*.toml`, is fixed in that repo's `.gitignore`.

### Document changes

- **Generated `README.md`:** the folder tree and the raw data folder follow the placement, and comments say `quant`, not `../quant`. Embedded, it adds that commands run from `research/`, where `.env` also lives, and one sentence about the hook: "If you open Claude at the strategy's root, copy the `LOG.md` hook from `research/.claude/settings.json` to the `.claude/settings.json` there."
- **Generated `CLAUDE.md`:** "This is a quant research repo" becomes "This is a quant research project", in both placements.
- **Root `README.md`:** how to embed, with the steps below.

### How to embed

`master` still has the old template, so this branch must be merged first. Until then, add `--checkout minimal-quant-template`.

```bash
cd ~/<repos>/<strategy>
git switch main && git switch -c chore/research-template
uvx cookiecutter git@github.com:outliers-capital/research-template.git
# project_name: <strategy>, placement: embedded
```

- **Existing `research/` folder:** cookiecutter stops rather than overwrite it. Ignored or untracked files from another branch survive the switch, so check that the folder is gone first, or use a clean worktree next to `quant`.
- **`LOG.md` hook:** Claude Code reads the [project settings](https://code.claude.com/docs/en/settings) of the folder where the session starts, so the hook in `research/.claude/` doesn't apply from the strategy's root. The template won't write outside `research/`, so copying it is a manual step. `research/CLAUDE.md` carries the written rule either way.
- **Shared files:** studies on parallel branches will sometimes conflict in the README index, `ARCHIVE.md` and `GLOSSARY.md`. These are small, line-by-line conflicts.

### Notes for Oracle

- `main` has no `research/`, but study branches do, and leftovers such as `research/_cache` can survive a switch.
- Existing studies stay in `research/<study>/` on their branches and keep working. Moving them is optional and separate.
- One conflict is certain: `research/spread-study` has its own `research/README.md` and `research/.gitignore`, which must be merged by hand, keeping its `_cache` and `output` ignore rules.

## Not included

- Importing strategy code (such as `oracle/python/strategy.py`) from an experiment. Studies would still have to add it to the path themselves.
- Embedding below the root of a repo, or several embedded projects in one repo.
- Updating projects already generated from the template.
- Migrating existing studies.

## How step 2 will be checked

The existing checks stay, and cover standalone and the GitHub script. New ones:

1. **Dirty check:** the generated project's `test_git_state` is extended, with the project in a subfolder of its temporary git repo. A tracked change outside the project makes the run dirty, and so does an untracked file inside it. An untracked file outside does not, nor do changes to `LOG.md`, `reports/` or `outputs/`.
2. **Names, paths and ignore rules:** one embedded project, generated inside a git repo that ignores `*.pdf`, with a strategy name that has a space. Folder, package, `quant` and raw data are right. PDF reports and `run.json` are tracked, and other outputs are not.
3. **Generated project:** the embedded project's own tests and ruff pass.

By hand, before merging: `make requirements` in an embedded project, on a machine with the compiler (and in a standalone one, if nobody has built one from this branch yet), and the `LOG.md` hook with Claude opened in `research/`.

Step 2 goes in one commit.
