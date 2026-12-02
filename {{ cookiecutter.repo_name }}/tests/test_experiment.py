import json

from {{ cookiecutter.module_name }}.experiment import (
    experiment_paths,
    load_config,
    save_run_info,
)


def test_experiment_paths_creates_folders_and_outputs_link(tmp_path):
    root = tmp_path / "experiments" / "001-demo"
    root.mkdir(parents=True)
    outputs_root = tmp_path / "outside"

    paths = experiment_paths(root / "run.py", outputs_root=outputs_root)

    assert paths.name == "001-demo"
    assert paths.reports.is_dir()
    assert paths.outputs == outputs_root / "001-demo"
    assert paths.outputs.is_dir()
    assert (root / "outputs").resolve() == paths.outputs.resolve()
    # Idempotent: a second call keeps the existing link.
    experiment_paths(root / "run.py", outputs_root=outputs_root)


def test_config_and_run_info(tmp_path):
    root = tmp_path / "002-demo"
    root.mkdir()
    (root / "config.toml").write_text("seed = 7\n")
    paths = experiment_paths(root / "run.py", outputs_root=tmp_path / "outside")

    config = load_config(paths)
    info = json.loads(save_run_info(paths, config).read_text())

    assert config == {"seed": 7}
    assert info["experiment"] == "002-demo"
    assert info["config"] == {"seed": 7}
    assert "commit" in info and "dirty" in info
