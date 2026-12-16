import json
import subprocess

from {{ cookiecutter.module_name }}.experiment import (
    _IGNORE_RUN_RECORDS,
    _git,
    _is_dirty,
    experiment_paths,
    load_config,
    save_run_info,
)


def test_experiment_paths_creates_folders(tmp_path):
    root = tmp_path / "experiments" / "001-demo"
    root.mkdir(parents=True)

    paths = experiment_paths(root / "run.py")

    assert paths.name == "001-demo"
    assert paths.reports == root / "reports" and paths.reports.is_dir()
    assert paths.outputs == root / "outputs" and paths.outputs.is_dir()
    # Idempotent: a second call keeps the existing folders.
    experiment_paths(root / "run.py")


def test_config_and_run_info(tmp_path):
    root = tmp_path / "002-demo"
    root.mkdir()
    (root / "config.toml").write_text("seed = 7\n")
    paths = experiment_paths(root / "run.py")

    config = load_config(paths)
    info = json.loads(save_run_info(paths, config).read_text())

    assert config == {"seed": 7}
    assert info["experiment"] == "002-demo"
    assert info["config"] == {"seed": 7}
    assert {"commit", "dirty", "quant_commit", "quant_dirty"} <= info.keys()


def test_git_state(tmp_path):
    repo = tmp_path / "repo"
    outputs = repo / "experiments" / "001-demo" / "outputs"
    outputs.mkdir(parents=True)
    (outputs / ".gitkeep").touch()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", *identity, "commit", "-qm", "init"], cwd=repo, check=True)

    assert len(_git(repo, "rev-parse", "HEAD")) == 40
    assert _is_dirty(repo) is False

    # A run record alone doesn't count as a change; anything else does.
    (outputs / "run.json").touch()
    assert _is_dirty(repo, _IGNORE_RUN_RECORDS) is False
    (repo / "code.py").touch()
    assert _is_dirty(repo, _IGNORE_RUN_RECORDS) is True

    # Unknown, rather than clean, when there is no checkout.
    assert _git(tmp_path / "missing", "rev-parse", "HEAD") is None
    assert _is_dirty(tmp_path / "missing") is None
