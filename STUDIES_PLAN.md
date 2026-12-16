# Plan: make the study the unit, and allow the template inside a strategy repo

Status: the four decisions below were agreed on 2026-12-16. A reviewer agent then checked the plan against the repos, and its corrections are included. Step 1 (studies, standalone) is implemented in `673f7e9`; step 2 (embedding) is not started. `METHOD.md` was restructured afterwards, so its rule numbers and text quoted below are out of date. Delete this file once the change is merged.

## Goal

1. A repo can hold many studies. A **study** is one question with its own hypothesis, splits, log and experiments.
2. The same layout works in two places: as its own repo (**standalone**), or as a folder inside a strategy repo such as Oracle (**embedded**).

Only `research-template` changes. Nothing is written to Oracle.

## Decisions (agreed)

| # | Question | Decision | Rejected alternative |
|---|---|---|---|
| 1 | Where do studies go in a strategy repo? | `research/studies/<study>/`, the same as standalone | `research/<study>/`, as Oracle's branches do today. One level less, but studies sit next to `tests/`, `data/` and the package |
| 2 | Which documents belong to a study? | `IDEA.md` and `LOG.md` per study; `METHOD.md`, `GLOSSARY.md` and `ARCHIVE.md` shared | `ARCHIVE.md` per study too. Fewer merge conflicts, but no single place to see what was dropped |
| 3 | How often can test data be used? | Once per study, with reuse across studies declared (text below) | Once per repo. Stricter, but a strategy repo would soon have no test data left |
| 4 | Where does an embedded project's raw data go? | `~/Documents/Outliers/data/oracle`, so new day folders sit beside Oracle's `raw/`, `reports/` and `studies/` | `data/oracle/raw` |

## Layout

Standalone, in `my-research/`. Embedded, the same tree goes in `oracle/research/`.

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
│           └── 001-name/  <- run.py, config.toml, reports/, outputs/ (as today)
├── tests/
└── <package>/             <- Code shared by experiments
```

- The two templates get their own folder. With `studies/_template/experiments/_template/`, every new study would carry a copy of the experiment template.
- A new project starts with no studies. The first step is `make study NAME=...`.
- Experiment numbers restart at 001 in each study, so parallel branches don't compete for numbers. Shared documents therefore write `max-exposure/001`, not `001`.
- `studies/` and `templates/study/experiments/` need a `.gitkeep`. Git doesn't store empty folders, so a clone would lose them.

## Commands

```bash
make study NAME=max-exposure                       # creates studies/max-exposure
make experiment STUDY=max-exposure NAME=lot-depth  # creates .../experiments/001-lot-depth
make run STUDY=max-exposure E=001
```

- `STUDY` can be left out when the repo has exactly one study. With several, the command stops and lists them.
- With no studies, `make experiment` and `make run` stop and point to `make study`.
- `make study` accepts lowercase names with hyphens that start with a letter. It refuses names that already exist, that git would ignore (`build`, `dist`, `env`) or that match a package module (`config`, `dataset`, `experiment`).
- It ends with a reminder to add a row to the index and fill in the title of `IDEA.md`.
- The Makefile sets `SHELL := /bin/bash`. This fixes an existing bug: under `dash`, the default shell on Ubuntu, `make experiment` fails to compute the number, creates `experiments/-name` and still reports success.

## Document changes

### Generated README.md

An index of studies replaces the single `**Status:**` line:

```markdown
| Study | Question | Status | Exploration period | Test period |
|-------|----------|--------|--------------------|-------------|
```

These sections also change. Those marked * depend on the placement:

- "Start here", the experiment commands and the code layout
- Setup*: folder tree, `../quant` and the sibling repos line
- Data*: raw data folder
- `LOG.md` protection*: embedded only, see below
- `.env`*: it is found when commands run from the project folder, as `make` does, and not from Oracle's root

### METHOD.md

The process and good practices stay as they are. New text under the introduction:

> Work is organized in **studies**. A study is one question, with its own `IDEA.md`, `LOG.md` and experiments in `studies/<name>/`. Below, `IDEA.md` and `LOG.md` mean those of the study.

Rule 4 becomes:

> **Test data counts as test data only once per study.** After you've seen a result on it, it is exploration data for that study, and the next test needs unseen data. Tests written down together can share one look; the report says how many there were. A period is not unseen if the study's idea came from results on it, exploratory or not, even in another study. If another study already used the period, to explore or to test, `IDEA.md` and the report say so.

Rule 6 says `make run STUDY=... E=NNN`.

Conventions:

- "One folder per experiment" becomes `studies/<study>/experiments/NNN-name/`.
- New: **the index in `README.md` is current.** Each study has a row with its question, status, and exploration and test periods.
- New: **studies never import from each other.** Code shared within one study goes in a package module named after it (`<package>/max_exposure.py`). Code shared by several studies goes in a general module.
- New: **datasets used by one study are saved under its name**, for example `save_intermediate(df, "max-exposure/panel")`. `dataset.py` already supports this.

### Other documents

- **IDEA.md, LOG.md:** move to `templates/study/`. The title of `IDEA.md` becomes `# <Study name>`, filled in by the researcher. "Data & splits" also asks which other studies used the same periods.
- **ARCHIVE.md, GLOSSARY.md:** entries name the study they come from. "Specific to this idea" becomes "specific to this project".
- **CLAUDE.md:** new paths, and "read the `IDEA.md` of the study you are working on".
- **Root README:** replaces "One repo per research idea", and explains how to embed the template.

## Code changes

| File | Change |
|---|---|
| `cookiecutter.json` | New `placement` question and the naming rules below |
| `config.py` | `STUDIES_DIR` replaces `EXPERIMENTS_DIR`. `QUANT_ROOT` depends on the placement. `PROJECT_NAME` is the name of the raw data folder |
| `experiment.py` | `ExperimentPaths` gets `study`, the folder above `experiments/` (`None` if there isn't one), and `run.json` records it. New "dirty" rule, below. `_IGNORE_RUN_RECORDS` is replaced by patterns for `reports/`, `outputs/` and `LOG.md` in every study |
| `.gitignore` | `outputs/` rules move to `/studies/*/experiments/*/outputs/`. Reports are explicitly kept, in a rule placed next to these, so later rules such as `.DS_Store` still apply |
| `Makefile` | `make study`, and `STUDY=` in `make experiment` and `make run` |
| `pyproject.toml` | `quant` path depends on the placement; ruff covers `studies/` and `templates/` |
| Comments and docstrings | Old paths in `config.py`, `experiment.py`, `run.py`, the Makefile and `ARCHIVE.md` |
| `tests/` (both levels) | Updated for the new paths, plus the checks below |

Two of these fix problems that only appear when embedded. I reproduced both in a scratch repo:

- **Uncommitted changes in Java are missed.** The current check only looks inside its own folder, so `run.json` would say "clean" with strategy code modified. New rule: a run is dirty if any tracked file in the git repo changed, or if there are untracked files inside the project folder. Files that can't change a result don't count: the `reports/` and `outputs/` of any experiment, and `LOG.md`. `IDEA.md` does count, since the hypothesis should be committed before a test. Today only `run.json` is excluded, so a run that writes a report, or rewrites a result tracked with `git add -f`, marks the next run dirty with no code change. Untracked files elsewhere in Oracle are ignored; otherwise one stray file would make every run dirty. The cost is that a new Java file not yet added to git isn't noticed.
- **PDF reports would be ignored.** Oracle's `.gitignore` has `*.pdf`. Adding `!/studies/*/experiments/*/reports/**` to the research `.gitignore` overrides it.

I'd also fix the two commented hints in `pyproject.toml`, which don't work today:

- `features`: the package is called `features-research` and lives in `../features/research` (`../../features/research` when embedded). The dependency, the source and the `no-build-isolation-package` entry all need that name.
- `oracle`: removed. The repo has no `pyproject.toml` at its root, so it can't be installed.

## Embedding in a strategy repo

Cookiecutter gets one new question, `placement`: `standalone` (default) or `embedded`.

| | Standalone | Embedded, `project_name=oracle` |
|---|---|---|
| Folder | `my-research/` | `research/` (editable when prompted) |
| Package | `my_research` | `oracle_research` |
| `quant` | `../quant` | `../../quant` |
| Raw data | `data/my-research` | `data/oracle` |

Naming rules, where the *slug* is `project_name` in lowercase with hyphens:

- **Standalone:** folder = slug, package = slug with underscores, raw data = slug. Same as today.
- **Embedded:** folder = `research`, package = slug with underscores plus `_research`, raw data = slug.
- `placement` is asked before the folder name, with `standalone` listed first so the GitHub flow keeps using it.

The GitHub "Use this template" flow stays standalone only. To embed:

```bash
cd ~/<repos>/oracle
git switch main && git switch -c chore/research-template
uvx cookiecutter git@github.com:outliers-capital/research-template.git
# project_name: oracle, placement: embedded
```

- **Existing `research/` folder:** cookiecutter stops rather than overwrite it. Oracle's `main` has no `research/`, but ignored or untracked files from a study branch (such as `research/_cache`) survive the switch. Check that the folder is gone first, or use a clean worktree next to `quant`.
- **`LOG.md` protection:** per the [Claude Code docs](https://code.claude.com/docs/en/settings), project settings are read from the folder where the session starts, and [aren't inherited from parent folders](https://code.claude.com/docs/en/large-codebases). The hook is therefore needed in both `research/.claude/` and Oracle's root `.claude/`. The template won't write outside `research/`, so the README gives the block to copy. The docs don't mention hooks in subfolders explicitly, so this gets one manual test. `research/CLAUDE.md` carries the written rule either way.
- **Location of the checkout:** `quant` must be next to the Oracle checkout. A git worktree somewhere else would not find it, which is already true for standalone repos.

### Existing Oracle studies

They stay in `research/<study>/` on their branches and keep working. Moving them is optional and separate. One conflict is certain: `research/spread-study` has its own `research/README.md` and `research/.gitignore`, which must be merged by hand, keeping its `_cache` and `output` ignore rules.

Studies on parallel branches will sometimes conflict in the shared files (the README index, `ARCHIVE.md`, `GLOSSARY.md`). These are small, line-by-line conflicts.

`features` already uses `research/` for an installable package, so embedding there needs another folder name and another package name: `features_research` would clash with the existing `features-research`.

## Not included

- Importing strategy code (such as `oracle/python/strategy.py`) from an experiment. It isn't a package, so studies would still have to add it to the path themselves.
- Updating projects already generated from the template.
- Migrating existing Oracle studies.

## How it will be checked

Every template test runs for both placements.

Today these tests only render, lint and number experiments; they never run the generated code. They will also run the generated project's own tests, with a small stand-in for `quant` and for `uv`, so nothing is compiled. I tried this with `make run` and it works.

New checks:

1. `make study`, `make experiment` and `make run` work with one study and with several, and fail clearly with none, or when `STUDY` is missing or wrong. Bad study names are refused.
2. Embedded in a git repo that ignores `*.pdf`: PDF reports are tracked, `outputs/` is ignored, and `run.json` is tracked.
3. Embedded: a tracked change outside `research/` makes the run dirty, and so does an untracked file inside it. An untracked file outside does not, nor do changes to the `LOG.md`, `reports/` or `outputs/` of any study. Running the same experiment twice, with a report and a force-added output, stays clean.
4. `quant` and raw data paths are right for each placement.
5. Embedding does not change any file outside `research/`.
6. The GitHub initialization script still produces a standalone project.
7. In a fresh `git clone` of a generated project, the commands work and every file of a new study and experiment can be tracked.

By hand, before merging: `make requirements` once for each placement on a machine with the compiler, and the `LOG.md` hook with Claude opened at Oracle's root and in `research/`.

## Order of work

1. Studies, standalone only: layout, commands, documents and tests.
2. Embedding: `placement`, paths, git fixes and tests.

One commit each, so the first can be used without the second.
