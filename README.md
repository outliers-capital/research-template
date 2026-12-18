# research-template

A minimal [cookiecutter](https://cookiecutter.readthedocs.io/) template for quant research at
Outliers Capital. Generated projects depend on [`quant`](https://github.com/outliers-capital/quant)
(cloned next to the repo), use uv and ruff, and keep raw data in quant's data folder.

A repo holds one or more **studies**. Each study is one question, in `studies/<study>/`, with
its `IDEA.md`, a human-only `LOG.md` and numbered `experiments/NNN-name/` folders, each with
a tracked `reports/` and a git-ignored `outputs/` (except its `run.json`). `METHOD.md`,
`GLOSSARY.md` and `ARCHIVE.md` are shared by all studies. See the generated `README.md` for
the full layout.

A project can be **standalone** (its own repo) or **embedded** (the `research/` folder of a
strategy repo). The layout is the same.

Forked from [cookiecutter-data-science](https://github.com/drivendataorg/cookiecutter-data-science)
by DrivenData and cut down to the essentials. Original license (MIT) preserved in `LICENSE`.

## Usage

Project names must follow the rules in [Project names](#project-names).

### On GitHub (recommended for a standalone project)

1. Click **Use this template** → **Create a new repository** in `outliers-capital`. The repo
   name becomes the project name. The description is used too.
2. The **Initialize from template** workflow renders the project into an `initialize` branch
   and opens a PR from it. Review the PR, especially `author_name`, and merge it.

   If no PR appears, open it by hand at
   `https://github.com/outliers-capital/<repo>/compare/master...initialize`. The workflow opens
   the PR only if the org setting *Allow GitHub Actions to create and approve pull requests* is on.
   When it is off, the run still succeeds, and its log prints the same link.
3. Clone the repo next to your `quant/` checkout, then `cp .env.example .env` and follow the
   generated README.

If the workflow didn't run, start it from the repo's **Actions** tab.

The template's workflows stay in the new repo, because the workflow's token can't change workflow
files. They do nothing there, and you can delete them by hand.

### Locally with cookiecutter

Run it from the folder that contains your `quant/` checkout:

```bash
cd ~/<path-to-your-repos-folder>
uvx --python 3.11 cookiecutter git@github.com:outliers-capital/research-template.git
```

Keep the default `placement`, `standalone`. See the generated project's `README.md` for setup.
Pin a version with `--checkout <tag>`.

### Inside a strategy repo

The strategy repo must be cloned next to `quant/` and have no `research/` at its root. Run
cookiecutter from that root:

```bash
cd ~/<path-to-your-repos-folder>/<strategy>
git switch main && git switch -c chore/research-template
uvx --python 3.11 cookiecutter git@github.com:outliers-capital/research-template.git
# project_name: <strategy>, placement: embedded
```

This creates `research/`, with its own environment, and writes nothing outside it. For a strategy
called `My Strategy`, the package is `my_strategy_research` and raw data goes to
`~/Documents/Outliers/data/research/my-strategy`. Then follow the setup in `research/README.md`.

- **Existing `research/` folder:** cookiecutter stops rather than overwrite it. Ignored or
  untracked files from another branch survive a `git switch`, so check that the folder is gone
  first, or use a clean worktree next to `quant/`.
- **`LOG.md` hook:** Claude Code reads the settings of the folder where the session starts, so
  the hook in `research/.claude/settings.json` doesn't apply from the strategy's root. To have it
  there too, add it to the `.claude/settings.json` at the root, keeping what that file already
  has. It blocks Claude's edit tools on any file named `LOG.md`, but not shell commands.
- **`.env`:** research uses the one at the strategy's root, so both share the same `MONGODB_URI` and
  `OUTLIERS_DATA_DIR`. The strategy's `.gitignore` must cover it.
- **Ignore rules:** the strategy's `.gitignore` also applies inside `research/`. Reports and
  `run.json` are tracked anyway. If it hides anything else, such as `*.toml`, fix it there.
- **Shared files:** studies on parallel branches will sometimes conflict in the index of
  `README.md`, `ARCHIVE.md` and `GLOSSARY.md`. These are small, line-by-line conflicts.

### Project names

The name of the Python package comes from the project name: `My Strategy` becomes `my_strategy`, or
`my_strategy_research` in an embedded project. A project name must start with a letter and have only
unaccented letters, digits, spaces, `-` and `_`. Standalone projects can't be called `quant`,
`features`, a Python keyword, or the name of a standard library module, such as `signal`, or of a
direct dependency of `quant` or the template, such as `holidays`. Other names stop the generation
with an error. On GitHub, the workflow fails and opens no PR: rename the repo and run the workflow
again from the **Actions** tab.

## Developing the template

```bash
make test   # generates projects into a temp dir and runs ruff + their tests
```
