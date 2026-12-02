import json

from {{ cookiecutter.module_name }}.experiment import (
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
    assert "commit" in info and "dirty" in info
