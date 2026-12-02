"""Paths, config and run records for experiments in ``experiments/NNN-short-name/``.

Each experiment keeps its code, ``config.toml`` and small ``reports/`` in the repo. Heavy
outputs (models, predictions, logs) go to ``EXPERIMENT_OUTPUTS_DIR/<name>``, outside the
repo; ``experiments/<name>/outputs`` is a git-ignored symlink to it.
"""

from dataclasses import dataclass
import datetime
import json
from pathlib import Path
import subprocess
import tomllib
from typing import Any

from {{ cookiecutter.module_name }}.config import EXPERIMENT_OUTPUTS_DIR, PROJ_ROOT


@dataclass(frozen=True)
class ExperimentPaths:
    """Locations of one experiment."""

    root: Path  # experiments/<name>/ (tracked)
    reports: Path  # experiments/<name>/reports/ (tracked, keep small)
    outputs: Path  # EXPERIMENT_OUTPUTS_DIR/<name>/ (outside the repo)

    @property
    def name(self) -> str:
        return self.root.name


def experiment_paths(
    script: str | Path, outputs_root: Path = EXPERIMENT_OUTPUTS_DIR
) -> ExperimentPaths:
    """Return (and create) the paths of the experiment that contains `script`.

    Call it as ``experiment_paths(__file__)``. Also links ``<root>/outputs`` to the
    outputs folder, so outputs are browsable next to the code.
    """
    root = Path(script).resolve().parent
    paths = ExperimentPaths(root=root, reports=root / "reports", outputs=outputs_root / root.name)
    paths.reports.mkdir(exist_ok=True)
    paths.outputs.mkdir(parents=True, exist_ok=True)
    link = root / "outputs"
    if not link.exists() and not link.is_symlink():
        link.symlink_to(paths.outputs, target_is_directory=True)
    return paths


def load_config(paths: ExperimentPaths) -> dict[str, Any]:
    """Read ``<root>/config.toml`` (empty dict if there is none)."""
    path = paths.root / "config.toml"
    return tomllib.loads(path.read_text()) if path.is_file() else {}


def _git(*args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", *args], cwd=PROJ_ROOT, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def save_run_info(paths: ExperimentPaths, config: dict[str, Any]) -> Path:
    """Write ``outputs/run.json``: when it ran, the commit, whether it was dirty, the config."""
    info = {
        "experiment": paths.name,
        "started_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "commit": _git("rev-parse", "HEAD"),
        "dirty": bool(_git("status", "--porcelain")),
        "config": config,
    }
    path = paths.outputs / "run.json"
    path.write_text(json.dumps(info, indent=2, default=str) + "\n")
    return path
