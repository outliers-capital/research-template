# CLAUDE.md

This is a quant research project, organized in studies. Read `README.md` first, then
`METHOD.md` (how we work) and the `IDEA.md` of the study you are working on.

- Each study's `LOG.md` is written by humans only. Never edit, append to, or rewrite it.
- Studies live in `studies/<study>/`, and their experiments in `experiments/NNN-name/` inside it. Create them with `make study` and `make experiment`.
- The `run.py` docstring starts with `Explore:` or `Test:` and states its question.
- Get paths from `experiment_paths(__file__)`; `outputs/` is git-ignored except `run.json`, `reports/` is tracked.
- End `run.py` with `finish_run(paths)`.
- Experiments and studies never import from each other; shared code moves into `{{ cookiecutter.module_name }}/`.
