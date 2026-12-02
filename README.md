# research-template

A minimal [cookiecutter](https://cookiecutter.readthedocs.io/) template for quant research at
Outliers Capital. Generated projects depend on [`quant`](https://github.com/outliers-capital/quant)
(expected as a sibling checkout), use uv and ruff, and follow quant's data-cache convention.

Forked from [cookiecutter-data-science](https://github.com/drivendataorg/cookiecutter-data-science)
by DrivenData and cut down to the essentials. Original license (MIT) preserved in `LICENSE`.

## Usage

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
