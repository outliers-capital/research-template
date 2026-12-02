"""Smoke tests: the template renders, and the generated project is well-formed.

These do not install the generated project (that compiles ../quant); see the
generated project's own tests for that.
"""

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
