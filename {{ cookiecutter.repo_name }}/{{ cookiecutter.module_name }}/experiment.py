"""Paths, config and run records for ``studies/<study>/experiments/NNN-short-name/``.

Each experiment keeps its code, ``config.toml`` and ``reports/`` (reports explaining the
experiment: Markdown, HTML, PDF) in the repo. Other outputs (models, predictions, logs) go
to ``outputs/``, whose contents are git-ignored except ``run.json``.
"""

from dataclasses import dataclass
import datetime
import json
from pathlib import Path
import subprocess
import tomllib
from typing import Any

from {{ cookiecutter.module_name }}.config import PROJ_ROOT, QUANT_ROOT


@dataclass(frozen=True)
class ExperimentPaths:
    """Locations of one experiment."""

    root: Path  # studies/<study>/experiments/<name>/ (tracked)
    reports: Path  # <root>/reports/ (tracked)
    outputs: Path  # <root>/outputs/ (git-ignored except run.json)

    @property
    def name(self) -> str:
        return self.root.name

    @property
    def study(self) -> str | None:
        """The folder above ``experiments/``, or None if the experiment isn't in a study."""
        parent = self.root.parent
        return parent.parent.name if parent.name == "experiments" else None


def experiment_paths(script: str | Path) -> ExperimentPaths:
    """Return (and create) the paths of the experiment that contains `script`.

    Call it as ``experiment_paths(__file__)``, also from a subfolder of the experiment. For a
    script outside ``studies/<study>/experiments/``, the root is the script's own folder.
    """
    folder = Path(script).resolve().parent
    root = next(
        (f for f in (folder, *folder.parents) if f.match("studies/*/experiments/*")), folder
    )
    paths = ExperimentPaths(root=root, reports=root / "reports", outputs=root / "outputs")
    paths.reports.mkdir(exist_ok=True)
    paths.outputs.mkdir(exist_ok=True)
    return paths


def load_config(paths: ExperimentPaths) -> dict[str, Any]:
    """Read ``<root>/config.toml`` (empty dict if there is none)."""
    path = paths.root / "config.toml"
    return tomllib.loads(path.read_text()) if path.is_file() else {}


# Files that can't change a result: what runs write, LOG.md and Jupyter checkpoints. Changes
# to them must not make a run look dirty.
_NOT_CODE = (
    ":(exclude,glob)studies/*/experiments/*/reports/**",
    ":(exclude,glob)studies/*/experiments/*/outputs/**",
    ":(exclude,glob)studies/*/LOG.md",
    ":(exclude,glob)**/.ipynb_checkpoints/**",
)

# Files that make a run dirty even when git ignores them.
_CODE = tuple(
    f"{folder}/*{suffix}"
    for folder in ("studies", Path(__file__).parent.name)
    for suffix in (".py", ".toml")
)


def _git(repo: Path, *args: str) -> str | None:
    """Output of a git command in `repo`, or None if it fails."""
    try:
        out = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def _is_dirty(folder: Path, *exclude: str, code: tuple[str, ...] = ()) -> bool | None:
    """Whether there are uncommitted changes, or None if git can't tell.

    Changes to tracked files count in the whole repo that holds `folder`; untracked files,
    only inside `folder`. Files that git ignores count only if they match `code`. The `exclude`
    and `code` pathspecs are relative to `folder`.
    """
    tracked = _git(folder, "status", "--porcelain", "--untracked-files=no", "--", ":/", *exclude)
    untracked = _git(folder, "ls-files", "--others", "--exclude-standard", "--", ".", *exclude)
    ignored = ""
    if code:
        list_ignored = ("ls-files", "--others", "--ignored", "--exclude-standard")
        ignored = _git(folder, *list_ignored, "--", *code, *exclude)
    if tracked is None or untracked is None or ignored is None:
        return None
    return bool(tracked or untracked or ignored)


def save_run_info(paths: ExperimentPaths, config: dict[str, Any]) -> Path:
    """Write ``outputs/run.json``: when it ran, the config, and the state of this repo and quant.

    ``dirty`` is true if any tracked file of the git repo has uncommitted changes, also outside
    this project, or if the project has untracked files. Files that git ignores count only if
    they are ``.py`` or ``.toml`` files in ``studies/`` or the package. ``reports/``,
    ``outputs/`` and ``LOG.md`` don't count.

    ``started_at`` and ``finished_at`` are in local time. ``finished_at`` is null until
    `finish_run` is called.
    """
    info = {
        "study": paths.study,
        "experiment": paths.name,
        "started_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "finished_at": None,
        "commit": _git(PROJ_ROOT, "rev-parse", "HEAD"),
        "dirty": _is_dirty(PROJ_ROOT, *_NOT_CODE, code=_CODE),
        "quant_commit": _git(QUANT_ROOT, "rev-parse", "HEAD"),
        "quant_dirty": _is_dirty(QUANT_ROOT),
        "config": config,
    }
    path = paths.outputs / "run.json"
    path.write_text(json.dumps(info, indent=2, default=str) + "\n")
    return path


def finish_run(paths: ExperimentPaths) -> None:
    """Record in ``outputs/run.json`` that the run finished.

    Call it at the end of the script, after `save_run_info`.
    """
    path = paths.outputs / "run.json"
    info = json.loads(path.read_text())
    info["finished_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    path.write_text(json.dumps(info, indent=2) + "\n")
