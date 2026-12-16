"""Smoke tests: the template renders, and the generated project is well-formed.

These do not install the generated project (that compiles ../quant); see the
generated project's own tests for that.
"""

import json
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
from cookiecutter.main import cookiecutter

TEMPLATE_ROOT = Path(__file__).parents[1].resolve()


@pytest.fixture(scope="module")
def project(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("generated")
    cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        output_dir=str(out),
        extra_context={
            "project_name": "My Test Project",
            "author_name": "Test Author",
            "description": 'A "quoted" test project',
        },
    )
    return out / "my-test-project"


def test_names_are_derived(project):
    assert project.name == "my-test-project"
    assert (project / "my_test_project" / "__init__.py").is_file()
    assert (project / "my_test_project" / "config.py").is_file()
    assert (project / "my_test_project" / "dataset.py").is_file()


def test_idea_layout(project):
    for doc in ("IDEA.md", "LOG.md", "METHOD.md", "GLOSSARY.md", "ARCHIVE.md", "CLAUDE.md"):
        assert (project / doc).is_file(), doc
    template = project / "experiments" / "_template"
    assert (template / "run.py").is_file()
    assert (template / "config.toml").is_file()
    assert (template / "reports").is_dir()
    assert (template / "outputs" / ".gitkeep").is_file()
    for gone in ("models", "reports", "references", "notebooks"):
        assert not (project / gone).exists(), gone


def test_experiment_outputs_are_ignored_but_folder_is_kept(project, tmp_path):
    copy = tmp_path / "copy"
    shutil.copytree(project, copy)
    subprocess.run(["git", "init", "-q"], cwd=copy, check=True)
    outputs = copy / "experiments" / "001-demo" / "outputs"
    outputs.mkdir(parents=True)
    for name in (".gitkeep", "run.json", "model.pkl", "results.csv"):
        (outputs / name).touch()
    (copy / "experiments" / "001-demo" / "reports").mkdir()
    (copy / "experiments" / "001-demo" / "reports" / "report.md").touch()

    def ignored(rel):
        return subprocess.run(["git", "check-ignore", "-q", rel], cwd=copy).returncode == 0

    assert ignored("experiments/001-demo/outputs/model.pkl")
    assert ignored("experiments/001-demo/outputs/results.csv")
    assert not ignored("experiments/001-demo/outputs/.gitkeep")
    assert not ignored("experiments/001-demo/outputs/run.json")
    assert not ignored("experiments/001-demo/reports/report.md")


@pytest.mark.parametrize(
    ("file_path", "blocked"),
    [("/repo/LOG.md", True), ("LOG.md", True), ("/repo/IDEA.md", False), ("/repo/CATALOG.md", False)],
)
def test_claude_hook_blocks_edits_to_log(project, file_path, blocked):
    settings = json.loads((project / ".claude" / "settings.json").read_text())
    command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    result = subprocess.run(
        ["sh", "-c", command],
        input=json.dumps({"tool_input": {"file_path": file_path}}),
        capture_output=True,
        text=True,
    )
    assert result.returncode == (2 if blocked else 0), result.stderr


def test_make_experiment_numbers_sequentially(project, tmp_path):
    copy = tmp_path / "copy"
    shutil.copytree(project, copy)
    for name in ("first", "second"):
        subprocess.run(["make", "experiment", f"NAME={name}"], cwd=copy, check=True)
    created = sorted(p.name for p in (copy / "experiments").iterdir())
    assert created == ["001-first", "002-second", "_template"]


def test_no_unrendered_jinja(project):
    for path in project.rglob("*"):
        if path.is_file():
            text = path.read_text()
            assert "cookiecutter." not in text, path
            assert "{{" not in text, path
        assert "cookiecutter" not in path.name, path


def test_pyproject_is_valid_and_depends_on_sibling_quant(project):
    data = tomllib.loads((project / "pyproject.toml").read_text())
    assert data["project"]["name"] == "my_test_project"
    assert data["project"]["description"] == 'A "quoted" test project'
    assert data["project"]["requires-python"] == ">=3.11"
    assert any(d.startswith("quant") for d in data["project"]["dependencies"])
    assert data["tool"]["uv"]["sources"]["quant"] == {"path": "../quant", "editable": True}
    assert data["tool"]["uv"]["no-build-isolation-package"] == ["quant"]


def test_generated_code_passes_ruff(project):
    for cmd in (["ruff", "format", "--check"], ["ruff", "check"]):
        result = subprocess.run(
            ["uvx", *cmd], cwd=project, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stdout + result.stderr
