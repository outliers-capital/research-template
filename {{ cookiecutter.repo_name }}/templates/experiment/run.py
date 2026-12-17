"""Explore: <the question this experiment asks, in one or two lines>.

Start the first line with `Explore:` or `Test:` (see METHOD.md). Run with
`make run STUDY=<study> E=NNN`.
"""

from loguru import logger

from {{ cookiecutter.module_name }}.experiment import (
    experiment_paths,
    finish_run,
    load_config,
    save_run_info,
)


def main() -> None:
    paths = experiment_paths(__file__)
    config = load_config(paths)
    save_run_info(paths, config)
    logger.info(f"Running {paths.name} with {config}")

    # Models, predictions, logs -> paths.outputs (git-ignored)
    # Reports explaining the experiment (md, html, pdf) -> paths.reports

    finish_run(paths)


if __name__ == "__main__":
    main()
