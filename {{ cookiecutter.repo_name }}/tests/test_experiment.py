import json
import subprocess

from {{ cookiecutter.module_name }}.experiment import (
    _NOT_CODE,
    _git,
    _is_dirty,
    experiment_paths,
    finish_run,
    load_config,
    save_run_info,
)


def test_experiment_paths_creates_folders(tmp_path):
    root = tmp_path / "studies" / "momentum" / "experiments" / "001-demo"
    root.mkdir(parents=True)

    paths = experiment_paths(root / "run.py")

    assert paths.name == "001-demo"
    assert paths.study == "momentum"
    assert paths.reports == root / "reports" and paths.reports.is_dir()
    assert paths.outputs == root / "outputs" and paths.outputs.is_dir()
    # Idempotent: a second call keeps the existing folders.
    experiment_paths(root / "run.py")

    nested = root / "steps" / "experiments" / "fit"
    nested.mkdir(parents=True)
    assert experiment_paths(nested / "fit.py") == paths
    assert list(nested.iterdir()) == []


def test_config_and_run_info(tmp_path):
    root = tmp_path / "002-demo"
    root.mkdir()
    (root / "config.toml").write_text("seed = 7\n")
    paths = experiment_paths(root / "run.py")

    config = load_config(paths)
    info = json.loads(save_run_info(paths, config).read_text())

    assert config == {"seed": 7}
    assert info["experiment"] == "002-demo"
    assert info["study"] is None  # not inside studies/<study>/experiments/
    assert info["config"] == {"seed": 7}
    assert info["finished_at"] is None

    finish_run(paths)
    finished = json.loads((paths.outputs / "run.json").read_text())
    assert finished.pop("finished_at") >= info.pop("started_at")
    assert finished.items() >= {k: v for k, v in info.items() if k != "finished_at"}.items()
    assert {"commit", "dirty", "quant_commit", "quant_dirty"} <= info.keys()


def _commit_all(repo):
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", *identity, "commit", "-qm", "state"], cwd=repo, check=True)


def test_git_state(tmp_path):
    # The project is a subfolder of the git repo, as when it is embedded in a strategy.
    repo = tmp_path / "strategy"
    project = repo / "research"
    strategy_code = repo / "src" / "strategy.py"
    study = project / "studies" / "momentum"
    experiment = study / "experiments" / "001-demo"
    code = [study / "IDEA.md", experiment / "run.py", experiment / "config.toml"]
    not_code = [
        study / "LOG.md",
        experiment / "reports" / "report.md",
        experiment / "reports" / "figures" / "pnl.png",
        experiment / "outputs" / "run.json",
        experiment / "outputs" / "result.csv",
    ]
    experiment.mkdir(parents=True)
    strategy_code.parent.mkdir()
    for path in [*code, strategy_code]:
        path.write_text("v1")
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    _commit_all(repo)

    assert len(_git(project, "rev-parse", "HEAD")) == 40
    assert _is_dirty(project, *_NOT_CODE) is False

    # What runs write and the notebook don't count, whether new or modified.
    for version in ("v1", "v2"):
        for path in not_code:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(version)
        assert _is_dirty(project) is True
        assert _is_dirty(project, *_NOT_CODE) is False
        _commit_all(repo)

    # Nor do untracked files outside the project.
    (repo / "stray.py").write_text("v1")
    assert _is_dirty(project, *_NOT_CODE) is False
    _commit_all(repo)

    # Anything else does, including tracked files outside the project.
    for path in [*code, experiment / "helper.py", project / "new.py", strategy_code]:
        path.write_text("changed")
        assert _is_dirty(project, *_NOT_CODE) is True, path
        _commit_all(repo)

    # Unknown, rather than clean, when there is no checkout.
    assert _git(tmp_path / "missing", "rev-parse", "HEAD") is None
    assert _is_dirty(tmp_path / "missing") is None
