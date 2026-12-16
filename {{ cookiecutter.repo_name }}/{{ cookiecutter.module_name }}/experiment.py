"""Paths, config and run records for experiments in ``experiments/NNN-short-name/``.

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

    root: Path  # experiments/<name>/ (tracked)
    reports: Path  # experiments/<name>/reports/ (tracked)
    outputs: Path  # experiments/<name>/outputs/ (git-ignored except run.json)

    @property
    def name(self) -> str:
        return self.root.name


def experiment_paths(script: str | Path) -> ExperimentPaths:
    """Return (and create) the paths of the experiment that contains `script`.

    Call it as ``experiment_paths(__file__)``.
    """
    root = Path(script).resolve().parent
    paths = ExperimentPaths(root=root, reports=root / "reports", outputs=root / "outputs")
    paths.reports.mkdir(exist_ok=True)
    paths.outputs.mkdir(exist_ok=True)
    return paths


def load_config(paths: ExperimentPaths) -> dict[str, Any]:
    """Read ``<root>/config.toml`` (empty dict if there is none)."""
    path = paths.root / "config.toml"
    return tomllib.loads(path.read_text()) if path.is_file() else {}


# Run records are tracked, so writing one must not make the next run look dirty.
_IGNORE_RUN_RECORDS = ":(exclude,glob)experiments/*/outputs/run.json"


def _git(repo: Path, *args: str) -> str | None:
    """Output of a git command in `repo`, or None if it fails."""
    try:
        out = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def _is_dirty(repo: Path, *pathspecs: str) -> bool | None:
    """Whether `repo` has uncommitted changes, or None if git can't tell."""
    status = _git(repo, "status", "--porcelain", "--", ".", *pathspecs)
    return None if status is None else bool(status)


def save_run_info(paths: ExperimentPaths, config: dict[str, Any]) -> Path:
    """Write ``outputs/run.json``: when it ran, the config, and the state of this repo and quant."""
    info = {
        "experiment": paths.name,
        "started_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "commit": _git(PROJ_ROOT, "rev-parse", "HEAD"),
        "dirty": _is_dirty(PROJ_ROOT, _IGNORE_RUN_RECORDS),
        "quant_commit": _git(QUANT_ROOT, "rev-parse", "HEAD"),
        "quant_dirty": _is_dirty(QUANT_ROOT),
        "config": config,
    }
    path = paths.outputs / "run.json"
    path.write_text(json.dumps(info, indent=2, default=str) + "\n")
    return path
