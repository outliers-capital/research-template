# research-template

A minimal [cookiecutter](https://cookiecutter.readthedocs.io/) template for quant research at
Outliers Capital. Generated projects depend on [`quant`](https://github.com/outliers-capital/quant)
(expected as a sibling checkout), use uv and ruff, and follow quant's data-cache convention.

A repo holds one or more **studies**. Each study is one question, in `studies/<study>/`, with
its `IDEA.md`, a human-only `LOG.md` and numbered `experiments/NNN-name/` folders, each with
a tracked `reports/` and a git-ignored `outputs/` (except its `run.json`). `METHOD.md`,
`GLOSSARY.md` and `ARCHIVE.md` are shared by all studies. See the generated `README.md` for
the full layout.

Forked from [cookiecutter-data-science](https://github.com/drivendataorg/cookiecutter-data-science)
by DrivenData and cut down to the essentials. Original license (MIT) preserved in `LICENSE`.

## Usage

### On GitHub (recommended)

1. Click **Use this template** → **Create a new repository** in `outliers-capital`. The repo
   name becomes the project name. The description is used too.
2. The **Initialize from template** workflow renders the project and opens a PR
   (`initialize` branch). Review it, especially `author_name`, and merge it.
3. Clone the repo next to your `quant/` checkout, then `cp .env.example .env` and follow the
   generated README.

If the workflow didn't run, start it from the repo's **Actions** tab. Org settings that help:

- *Allow GitHub Actions to create and approve pull requests*. Without it, the branch
  is still pushed, but you open the PR yourself.
- An org secret `TEMPLATE_INIT_TOKEN` (fine-grained token with contents, pull requests
  and workflows: write). Without it, the template's workflows stay in the new repo
  (they do nothing there) because the default token can't change workflow files.

### Locally with cookiecutter

Run it from the folder that contains your `quant/` checkout:

```bash
cd ~/<path-to-your-repos-folder>
uvx cookiecutter git@github.com:outliers-capital/research-template.git
```

See the generated project's `README.md` for setup. Pin a version with `--checkout <tag>`.

## Developing the template

```bash
make test   # generates a project into a temp dir and runs ruff + its tests
```
