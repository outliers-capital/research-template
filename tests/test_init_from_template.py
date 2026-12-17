"""Tests for .github/scripts/init_from_template.py, the "Use this template" initializer.

Each test simulates a repo freshly created from the GitHub template (a verbatim copy of
this repo plus a .git directory) and checks what the initializer leaves behind.
"""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

import pytest

TEMPLATE_ROOT = Path(__file__).parents[1].resolve()
SCRIPT = TEMPLATE_ROOT / ".github" / "scripts" / "init_from_template.py"

_spec = importlib.util.spec_from_file_location("init_from_template", SCRIPT)
init_from_template = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(init_from_template)


@pytest.fixture
def template_repo(tmp_path) -> Path:
    """A copy of the template as GitHub's "Use this template" would create it."""
    repo = tmp_path / "echoes-alpha"
    shutil.copytree(
        TEMPLATE_ROOT,
        repo,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"),
    )
    (repo / ".git").mkdir()
    (repo / ".git" / "HEAD").write_text("ref: refs/heads/master\n")
    return repo


def _all_paths(root: Path) -> list[Path]:
    return [p for p in root.rglob("*") if ".git" not in p.relative_to(root).parts]


def test_replaces_template_with_rendered_project(template_repo):
    init_from_template.init_project(
        template_repo, "echoes-alpha", description="Echoes research", author="jac"
    )

    # Rendered project sits at the repo root.
    assert (template_repo / "echoes_alpha" / "config.py").is_file()
    assert (template_repo / "echoes_alpha" / "dataset.py").is_file()
    assert (template_repo / "Makefile").is_file()
    assert (template_repo / "README.md").read_text().startswith("# echoes-alpha")
    pyproject = tomllib.loads((template_repo / "pyproject.toml").read_text())
    assert pyproject["project"]["name"] == "echoes_alpha"
    assert pyproject["project"]["description"] == "Echoes research"
    assert pyproject["project"]["authors"] == [{"name": "jac"}]

    # Template-only files are gone, and nothing is left unrendered.
    for leftover in ("cookiecutter.json", "LICENSE", "tests/test_template.py", ".github"):
        assert not (template_repo / leftover).exists(), leftover
    for path in _all_paths(template_repo):
        assert "cookiecutter" not in path.name, path
        if path.is_file():
            assert "{{" not in path.read_text(), path

    # .git is untouched.
    assert (template_repo / ".git" / "HEAD").read_text() == "ref: refs/heads/master\n"


def test_keep_preserves_workflows_but_drops_the_rest_of_dot_github(template_repo):
    init_from_template.init_project(
        template_repo, "echoes-alpha", keep=(".github/workflows",)
    )

    assert (template_repo / ".github" / "workflows" / "init.yml").is_file()
    assert (template_repo / ".github" / "workflows" / "tests.yml").is_file()
    assert not (template_repo / ".github" / "scripts").exists()
    assert not (template_repo / "cookiecutter.json").exists()


def test_writes_committable_env_example(template_repo):
    init_from_template.init_project(template_repo, "echoes-alpha")

    example = (template_repo / ".env.example").read_text()
    assert "MONGODB_URI=" in example
    assert "DO NOT ADD THIS FILE TO VERSION CONTROL" not in example
    # .env itself stays git-ignored; .env.example must not be.
    gitignore = (template_repo / ".gitignore").read_text().splitlines()
    assert ".env" in gitignore
    assert ".env.example" not in gitignore


def test_defaults_when_description_and_author_are_empty(template_repo):
    init_from_template.init_project(template_repo, "Echoes_Alpha", description="", author="")

    pyproject = tomllib.loads((template_repo / "pyproject.toml").read_text())
    assert pyproject["project"]["name"] == "echoes_alpha"
    assert pyproject["project"]["description"]  # template default, not empty


def test_description_and_author_are_copied_literally(template_repo):
    description = 'uses {{ braces }}, {{ 7*7 }} and {% if %} 🚀'
    init_from_template.init_project(
        template_repo, "echoes-alpha", description=description, author="{{ jac }}"
    )

    project = tomllib.loads((template_repo / "pyproject.toml").read_text())["project"]
    assert project["description"] == description
    assert project["authors"] == [{"name": "{{ jac }}"}]


def test_cli_as_the_workflow_calls_it(template_repo):
    result = subprocess.run(
        [
            sys.executable,
            str(template_repo / ".github" / "scripts" / "init_from_template.py"),
            "--repo-name", "echoes-alpha",
            "--description", "",
            "--author", "jac",
            "--keep", ".github/workflows",
        ],
        cwd=template_repo,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (template_repo / "echoes_alpha" / "__init__.py").is_file()
    assert not (template_repo / ".github" / "scripts").exists()


def test_generated_project_passes_ruff(template_repo):
    init_from_template.init_project(template_repo, "echoes-alpha")
    for cmd in (["ruff", "format", "--check"], ["ruff", "check"]):
        result = subprocess.run(
            ["uvx", *cmd], cwd=template_repo, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stdout + result.stderr
