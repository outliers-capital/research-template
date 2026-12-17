"""Smoke tests: the template renders, and the generated project is well-formed.

These do not install the generated project (that compiles quant). Its code and its own
tests run against small stand-ins for quant and uv instead.
"""

import json
import os
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
from cookiecutter.exceptions import FailedHookException
from cookiecutter.main import cookiecutter

TEMPLATE_ROOT = Path(__file__).parents[1].resolve()
AUTHOR = 'Test "T" \\ Author 🚀'
DESCRIPTION = 'A "quoted" test \\ project 🚀'


@pytest.fixture(scope="module")
def project(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("generated")
    cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        output_dir=str(out),
        extra_context={
            "project_name": "My Test Project",
            "author_name": AUTHOR,
            "description": DESCRIPTION,
        },
    )
    return out / "my-test-project"


def git(*args, cwd, **kwargs):
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
    return subprocess.run(["git", *identity, *args], cwd=cwd, check=True, **kwargs)


@pytest.fixture
def clone(project, tmp_path) -> Path:
    """A fresh git clone of the generated project, as a colleague would get it."""
    origin = tmp_path / "origin"
    shutil.copytree(project, origin)
    git("init", "-q", cwd=origin)
    git("add", "-A", cwd=origin)
    git("commit", "-qm", "init", cwd=origin)
    git("clone", "-q", str(origin), str(tmp_path / "clone"), cwd=tmp_path)
    return tmp_path / "clone"


@pytest.fixture
def strategy(tmp_path) -> Path:
    """A strategy repo next to quant, with the template embedded in it and committed."""
    repos = tmp_path / "repos"
    for name in ("quant", "my-strategy"):
        (repos / name).mkdir(parents=True)
        (repos / name / ".gitignore").write_text("*.pdf\n*.html\nreports/\noutputs/\n")
        git("init", "-q", cwd=repos / name)
        git("add", "-A", cwd=repos / name)
        git("commit", "-qm", f"init {name}", cwd=repos / name)
    cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        output_dir=str(repos / "my-strategy"),
        extra_context={"project_name": "My Strategy", "placement": "embedded"},
    )
    git("add", "-A", cwd=repos / "my-strategy")
    git("commit", "-qm", "embed", cwd=repos / "my-strategy")
    return repos / "my-strategy"


@pytest.fixture
def make(clone, tmp_path):
    return make_runner(clone, tmp_path)


def make_runner(project, tmp_path):
    """Run make in `project`, with stand-ins for quant (not compiled) and uv (no sync)."""
    quant = tmp_path / "stubs" / "quant"
    quant.mkdir(parents=True)
    (quant / "__init__.py").touch()
    (quant / "config.py").write_text(
        f"from pathlib import Path\n\nDATA_CACHE_DIR = Path({str(tmp_path / 'data')!r})\n"
    )
    uv = tmp_path / "bin" / "uv"
    uv.parent.mkdir()
    uv.write_text(
        "#!/bin/sh\nshift  # run\n"
        f'exec "{shutil.which("uv")}" run --no-project --python 3.11 '
        '--with loguru --with python-dotenv --with pytest "$@"\n'
    )
    uv.chmod(0o755)
    env = {
        **os.environ,
        "PATH": f"{uv.parent}{os.pathsep}{os.environ['PATH']}",
        "PYTHONPATH": f"{quant.parent}{os.pathsep}{project}",
        "PYTHONDONTWRITEBYTECODE": "1",
    }

    def run(*args):
        return subprocess.run(["make", *args], cwd=project, env=env, capture_output=True, text=True)

    return run


def test_names_are_derived(project):
    assert project.name == "my-test-project"
    assert (project / "my_test_project" / "__init__.py").is_file()
    assert (project / "my_test_project" / "config.py").is_file()
    assert (project / "my_test_project" / "dataset.py").is_file()


def test_layout(project):
    for doc in ("METHOD.md", "GLOSSARY.md", "ARCHIVE.md", "CLAUDE.md"):
        assert (project / doc).is_file(), doc
    assert [p.name for p in (project / "studies").iterdir()] == [".gitkeep"]
    for path in (
        "study/IDEA.md",
        "study/LOG.md",
        "study/experiments/.gitkeep",
        "experiment/run.py",
        "experiment/config.toml",
        "experiment/reports/.gitkeep",
        "experiment/outputs/.gitkeep",
    ):
        assert (project / "templates" / path).is_file(), path
    for gone in ("IDEA.md", "LOG.md", "experiments", "models", "reports", "notebooks"):
        assert not (project / gone).exists(), gone


def test_only_outputs_are_ignored(clone, make):
    assert make("study", "NAME=momentum").returncode == 0
    assert make("experiment", "NAME=demo").returncode == 0
    experiment = clone / "studies" / "momentum" / "experiments" / "001-demo"
    for name in ("outputs/run.json", "outputs/model.pkl", "outputs/results.csv", "reports/r.md"):
        (experiment / name).touch()

    git("add", "-A", cwd=clone)
    staged = git("diff", "--cached", "--name-only", cwd=clone, capture_output=True, text=True)

    prefix = "studies/momentum/"
    assert sorted(staged.stdout.split()) == sorted(
        prefix + name
        for name in (
            "IDEA.md",
            "LOG.md",
            "experiments/.gitkeep",
            "experiments/001-demo/config.toml",
            "experiments/001-demo/outputs/.gitkeep",
            "experiments/001-demo/outputs/run.json",
            "experiments/001-demo/reports/.gitkeep",
            "experiments/001-demo/reports/r.md",
            "experiments/001-demo/run.py",
        )
    )


@pytest.mark.parametrize(
    ("file_path", "blocked"),
    [
        ("/repo/studies/momentum/LOG.md", True),
        ("LOG.md", True),
        ("/repo/studies/momentum/IDEA.md", False),
        ("/repo/CATALOG.md", False),
    ],
)
@pytest.mark.parametrize("separators", [(",", ":"), (", ", ": ")])
def test_claude_hook_blocks_edits_to_log(project, tmp_path, file_path, blocked, separators):
    only_grep = tmp_path / "bin"
    only_grep.mkdir()
    (only_grep / "grep").symlink_to(shutil.which("grep"))
    settings = json.loads((project / ".claude" / "settings.json").read_text())
    command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    tool_input = {"file_path": file_path, "old_string": "LOG.md"}
    result = subprocess.run(
        [shutil.which("sh"), "-c", command],
        input=json.dumps({"tool_input": tool_input}, separators=separators),
        env={"PATH": str(only_grep)},
        capture_output=True,
        text=True,
    )
    assert result.returncode == (2 if blocked else 0), result.stderr


def test_make_study_refuses_bad_names(clone, make):
    assert make("study", "NAME=momentum").returncode == 0
    for name in (
        "",
        "momentum",  # exists
        "Momentum",
        "two words",
        "a/b",
        "1-minute",  # could not be a module name
        "venv",  # ignored by git
        "config",  # a module of the package
    ):
        result = make("study", f"NAME={name}")
        assert result.returncode != 0, name
        assert result.stderr, name
    assert sorted(p.name for p in (clone / "studies").iterdir()) == [".gitkeep", "momentum"]


def test_study_can_be_left_out_only_when_there_is_one(clone, make):
    for target in (("experiment", "NAME=x"), ("run", "E=001")):
        result = make(*target)
        assert result.returncode != 0
        assert "make study" in result.stderr

    make("study", "NAME=momentum")
    assert make("experiment", "NAME=first").returncode == 0

    make("study", "NAME=max-exposure")
    for target in (("experiment", "NAME=x"), ("run", "E=001")):
        result = make(*target)
        assert result.returncode != 0
        assert "max-exposure\nmomentum\n" in result.stderr
        result = make(*target, "STUDY=nope")
        assert result.returncode != 0
        assert 'no study "nope"' in result.stderr


def test_make_experiment_numbers_within_each_study(clone, make):
    for study in ("momentum", "max-exposure"):
        make("study", f"NAME={study}")
    for study, name in (("momentum", "a"), ("momentum", "b"), ("max-exposure", "c")):
        assert make("experiment", f"STUDY={study}", f"NAME={name}").returncode == 0
    for number in ("008", "009"):  # not octal
        (clone / "studies" / "momentum" / "experiments" / f"{number}-old").mkdir()
    assert make("experiment", "STUDY=momentum", "NAME=d").returncode == 0
    assert make("experiment", "STUDY=momentum", "NAME=two words").returncode != 0
    ignored = make("experiment", "STUDY=momentum", "NAME=x.log")
    assert ignored.returncode != 0
    assert "git ignores" in ignored.stderr

    def created(study):
        return sorted(p.name for p in (clone / "studies" / study / "experiments").glob("[0-9]*"))

    assert created("momentum") == ["001-a", "002-b", "008-old", "009-old", "010-d"]
    assert created("max-exposure") == ["001-c"]


def test_make_run_records_the_run(clone, make):
    make("study", "NAME=momentum")
    make("experiment", "NAME=demo")
    experiment = clone / "studies" / "momentum" / "experiments" / "001-demo"
    script = experiment / "run.py"
    script.write_text(
        script.read_text().replace(
            "    # Models, predictions",
            '    (paths.reports / "report.md").write_text(str(paths.reports.stat().st_mtime_ns))\n'
            "    # Models, predictions",
        )
    )
    git("add", "-A", cwd=clone)
    git("commit", "-qm", "experiment", cwd=clone)

    def run():
        result = make("run", "E=001")
        assert result.returncode == 0, result.stdout + result.stderr
        return json.loads((experiment / "outputs" / "run.json").read_text())

    info = run()
    assert (info["study"], info["experiment"]) == ("momentum", "001-demo")
    assert len(info["commit"]) == 40
    assert info["finished_at"] >= info["started_at"]
    assert info["dirty"] is False
    # The first run wrote a report and a run record; that isn't a code change.
    assert (experiment / "reports" / "report.md").is_file()
    assert run()["dirty"] is False

    (experiment / "config.toml").write_text("seed = 1\n")
    assert run()["dirty"] is True
    assert make("run", "E=002").returncode != 0

    script.write_text(script.read_text().replace("    finish_run(paths)", "    raise ValueError"))
    assert make("run", "E=001").returncode != 0
    info = json.loads((experiment / "outputs" / "run.json").read_text())
    assert info["config"] == {"seed": 1}
    assert info["finished_at"] is None


def test_make_run_tells_apart_experiments_with_the_same_number(clone, make):
    make("study", "NAME=momentum")
    make("experiment", "NAME=one")
    experiments = clone / "studies" / "momentum" / "experiments"
    for name in ("001-one-more", "001-two"):
        shutil.copytree(experiments / "001-one", experiments / name)

    def recorded():
        return {p.parents[1].name for p in experiments.glob("*/outputs/run.json")}

    result = make("run", "E=001")
    assert result.returncode != 0
    for name in ("001-one", "001-one-more", "001-two"):
        assert f"studies/momentum/experiments/{name}/run.py\n" in result.stderr
    assert recorded() == set()

    for name, expected in (
        ("001-one", {"001-one"}),
        ("001-two", {"001-one", "001-two"}),
    ):
        result = make("run", f"E={name}")
        assert result.returncode == 0, result.stdout + result.stderr
        assert recorded() == expected

    shutil.rmtree(experiments / "001-one")
    for missing in ("002", "001-one"):  # 001-one-more still exists
        result = make("run", f"E={missing}")
        assert result.returncode != 0
        assert f"No experiment in momentum matches {missing}" in result.stderr
    assert recorded() == {"001-two"}


def test_run_is_dirty_when_git_ignores_its_code(strategy, tmp_path):
    research = strategy / "research"
    make = make_runner(research, tmp_path)
    make("study", "NAME=momentum")
    make("experiment", "NAME=demo")
    experiment = research / "studies" / "momentum" / "experiments" / "001-demo"
    with (strategy / ".gitignore").open("a") as gitignore:
        gitignore.write("lib/\n")

    def is_dirty_with(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        git("add", "-A", cwd=strategy)
        git("commit", "-qm", "state", "--allow-empty", cwd=strategy)
        assert make("run", "E=001").returncode == 0
        path.unlink()
        return json.loads((experiment / "outputs" / "run.json").read_text())["dirty"]

    assert is_dirty_with(experiment / "outputs" / "generated.py") is False
    assert is_dirty_with(experiment / ".ipynb_checkpoints" / "run-checkpoint.py") is False
    assert is_dirty_with(experiment / "lib" / "data.csv") is False
    assert is_dirty_with(experiment / "lib" / "helper.py") is True
    assert is_dirty_with(experiment / "lib" / "params.toml") is True
    assert is_dirty_with(research / "my_strategy_research" / "lib" / "helper.py") is True


def test_embedded_project_uses_the_strategy_env(strategy, tmp_path):
    research = strategy / "research"
    assert not (research / ".env").exists()
    quant = tmp_path / "stubs" / "quant"
    quant.mkdir(parents=True)
    (quant / "__init__.py").write_text("from quant import config\n")
    (quant / "config.py").write_text(
        "import os\nfrom pathlib import Path\n\nfrom dotenv import find_dotenv, load_dotenv\n\n"
        "load_dotenv(find_dotenv(usecwd=True))\n"
        'DATA_CACHE_DIR = Path(os.environ.get("OUTLIERS_DATA_DIR", "/default"))\n'
    )
    env = {k: v for k, v in os.environ.items() if k not in ("OUTLIERS_DATA_DIR", "MONGODB_URI")}
    env["PYTHONPATH"] = f"{quant.parent}{os.pathsep}{research}"

    def run(first_import, cwd, as_script=True):
        code = (
            f"import {first_import}\nimport os\n"
            "from my_strategy_research.config import RAW_DATA_DIR\n"
            'print(RAW_DATA_DIR, os.environ.get("MONGODB_URI"))\n'
        )
        script = research / "show.py"
        script.write_text(code)
        return subprocess.run(
            ["uv", "run", "--no-project", "--python", "3.11"]
            + ["--with", "loguru", "--with", "python-dotenv", "python"]
            + ([str(script)] if as_script else ["-c", code]),
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )

    result = run("my_strategy_research", research)
    assert result.stdout.strip() == "/default/research/my-strategy None"
    assert f"Add it to {strategy / '.env'}" in result.stderr

    (strategy / ".env").write_text("OUTLIERS_DATA_DIR=/data\nMONGODB_URI=uri\n")
    for first_import, cwd, as_script in (
        ("quant", research, True),
        ("quant", strategy, True),
        ("my_strategy_research", tmp_path, True),
        ("my_strategy_research", tmp_path, False),  # dotenv treats python -c like a REPL
    ):
        result = run(first_import, cwd, as_script)
        assert result.stdout.strip() == "/data/research/my-strategy uri"
        assert "MONGODB_URI is not set" not in result.stderr


@pytest.mark.parametrize(
    "name",
    [
        "2024-momentum",
        "foo.bar",
        "class",
        "signal",
        "quant",
        "features",
        "holidays",
        "scikit-learn",
    ],
)
def test_names_that_cannot_be_a_package_are_rejected(tmp_path, name):
    with pytest.raises(FailedHookException):
        cookiecutter(
            str(TEMPLATE_ROOT),
            no_input=True,
            output_dir=str(tmp_path),
            extra_context={"project_name": name},
        )
    assert not list(tmp_path.iterdir())


def test_generated_tests_pass(make):
    result = make("test")
    assert result.returncode == 0, result.stdout + result.stderr


def test_standalone_project_has_its_own_env(project, tmp_path):
    assert "/my-test-project." in (project / ".env").read_text()

    standalone = tmp_path / "my-test-project"
    shutil.copytree(project, standalone)
    (standalone / ".env").write_text("OUTLIERS_DATA_DIR=/data\n")
    quant = tmp_path / "stubs" / "quant"
    quant.mkdir(parents=True)
    (quant / "__init__.py").touch()
    (quant / "config.py").write_text(
        'import os\nfrom pathlib import Path\n\nDATA_CACHE_DIR = Path(os.environ["OUTLIERS_DATA_DIR"])\n'
    )
    env = {k: v for k, v in os.environ.items() if k != "OUTLIERS_DATA_DIR"}
    env["PYTHONPATH"] = f"{quant.parent}{os.pathsep}{standalone}"
    result = subprocess.run(
        ["uv", "run", "--no-project", "--python", "3.11"]
        + ["--with", "loguru", "--with", "python-dotenv", "python", "-c"]
        + ["from my_test_project.config import RAW_DATA_DIR; print(RAW_DATA_DIR)"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "/data/research/my-test-project"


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
    assert data["project"]["description"] == DESCRIPTION
    assert data["project"]["authors"] == [{"name": AUTHOR}]
    assert data["project"]["requires-python"] == ">=3.11"
    assert any(d.startswith("quant") for d in data["project"]["dependencies"])
    assert data["tool"]["uv"]["sources"]["quant"] == {"path": "../quant", "editable": True}
    assert data["tool"]["uv"]["no-build-isolation-package"] == ["quant"]


def test_embedded_names_and_paths(strategy):
    research = strategy / "research"
    assert (research / "my_strategy_research" / "config.py").is_file()
    config = (research / "my_strategy_research" / "config.py").read_text()
    assert 'PROJECT_NAME = "my-strategy"' in config  # raw data: data/research/my-strategy
    readme = (research / "README.md").read_text()
    assert readme.startswith("# My Strategy research\n")
    assert "data/research/my-strategy`" in readme

    data = tomllib.loads((research / "pyproject.toml").read_text())
    assert data["project"]["name"] == "my_strategy_research"
    quant = research / data["tool"]["uv"]["sources"]["quant"]["path"]
    assert quant.resolve() == (strategy.parent / "quant").resolve()
    test_no_unrendered_jinja(research)


def test_embedded_run_and_ignore_rules(strategy, tmp_path):
    research = strategy / "research"
    make = make_runner(research, tmp_path)
    assert make("study", "NAME=momentum").returncode == 0
    assert make("experiment", "NAME=demo").returncode == 0
    git("add", "-A", cwd=strategy)
    git("commit", "-qm", "experiment", cwd=strategy)

    result = make("run", "E=001")
    assert result.returncode == 0, result.stdout + result.stderr
    experiment = research / "studies" / "momentum" / "experiments" / "001-demo"
    info = json.loads((experiment / "outputs" / "run.json").read_text())
    assert info["dirty"] is False

    def head(repo):
        out = git("rev-parse", "HEAD", cwd=repo, capture_output=True, text=True)
        return out.stdout.strip()

    assert info["commit"] == head(strategy)
    assert info["quant_commit"] == head(strategy.parent / "quant")

    # Reports and the run record are tracked, whatever the strategy ignores.
    for name in ("outputs/model.pkl", "reports/r.html", "reports/r.pdf", "reports/.DS_Store"):
        (experiment / name).touch()
    (experiment / "reports" / "figures").mkdir()
    (experiment / "reports" / "figures" / "pnl.pdf").touch()
    git("add", "-A", cwd=strategy)
    staged = git("diff", "--cached", "--name-only", cwd=strategy, capture_output=True, text=True)
    prefix = "research/studies/momentum/experiments/001-demo/"
    assert staged.stdout.split() == [
        prefix + name
        for name in (
            "outputs/run.json",
            "reports/figures/pnl.pdf",
            "reports/r.html",
            "reports/r.pdf",
        )
    ]


def test_embedded_project_passes_its_tests_and_ruff(strategy, tmp_path):
    result = make_runner(strategy / "research", tmp_path)("test")
    assert result.returncode == 0, result.stdout + result.stderr
    test_generated_code_passes_ruff(strategy / "research")


def test_generated_code_passes_ruff(project):
    for cmd in (["ruff", "format", "--check"], ["ruff", "check"]):
        result = subprocess.run(
            ["uvx", *cmd], cwd=project, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stdout + result.stderr
