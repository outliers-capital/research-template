# CLAUDE.md

This is a quant research repo. Read `README.md` first; `IDEA.md` states the hypothesis and
`METHOD.md` how we work.

- `LOG.md` is written by humans only. Never edit, append to, or rewrite it.
- Experiments live in `experiments/NNN-name/`; the `run.py` docstring starts with `Explore:` or `Test:` and states its question.
- Get paths from `experiment_paths(__file__)`; `outputs/` is git-ignored except `run.json`, `reports/` is tracked.
- Code used by more than one experiment moves into `{{ cookiecutter.module_name }}/`.
