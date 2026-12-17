# /// script
# requires-python = ">=3.11"
# dependencies = ["cookiecutter==2.7.1"]
# ///
"""Turn a repo created with GitHub's "Use this template" into a rendered project.

GitHub copies the template verbatim. This renders it with cookiecutter (project name =
repo name), then replaces everything in the repo except ``.git`` (and any ``--keep``
paths) with the generated project. Run by ``.github/workflows/init.yml``.
"""

import argparse
from pathlib import Path
import shutil
import tempfile

from cookiecutter.main import cookiecutter

ENV_EXAMPLE_HEADER = "# Copy this file to .env and fill it in. .env is git-ignored.\n"


def _literal(value: str) -> str:
    """Return `value` marked so that cookiecutter copies it without rendering it."""
    return "{% raw %}" + value + "{% endraw %}"


def _clear(directory: Path, root: Path, keep: set[Path]) -> None:
    """Delete everything under `directory` except ``.git`` and the `keep` paths."""
    for child in directory.iterdir():
        rel = child.relative_to(root)
        if rel == Path(".git") or rel in keep:
            continue
        if child.is_dir() and not child.is_symlink():
            if any(rel in k.parents for k in keep):
                _clear(child, root, keep)
                continue
            shutil.rmtree(child)
        else:
            child.unlink()


def _write_env_example(project: Path) -> None:
    """Commit-safe copy of the git-ignored ``.env``, so clones know what to fill in."""
    env = project / ".env"
    if not env.is_file():
        return
    lines = [
        line
        for line in env.read_text().splitlines(keepends=True)
        if "DO NOT ADD THIS FILE TO VERSION CONTROL" not in line
    ]
    (project / ".env.example").write_text(ENV_EXAMPLE_HEADER + "".join(lines))


def init_project(
    repo_root: Path,
    repo_name: str,
    description: str | None = None,
    author: str | None = None,
    keep: tuple[str, ...] = (),
) -> None:
    """Render the template found in `repo_root` and replace the repo's contents with it."""
    repo_root = repo_root.resolve()
    context = {"project_name": repo_name}
    if description:
        context["description"] = _literal(description)
    if author:
        context["author_name"] = _literal(author)

    with tempfile.TemporaryDirectory() as tmp:
        generated = Path(
            cookiecutter(
                str(repo_root), no_input=True, output_dir=tmp, extra_context=context
            )
        )
        _clear(repo_root, repo_root, {Path(k) for k in keep})
        shutil.copytree(generated, repo_root, dirs_exist_ok=True, symlinks=True)

    _write_env_example(repo_root)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-name", required=True)
    parser.add_argument("--description", default="")
    parser.add_argument("--author", default="")
    parser.add_argument(
        "--keep",
        action="append",
        default=[],
        help="Path (relative to the repo root) to leave untouched. Repeatable.",
    )
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    init_project(
        args.repo_root,
        args.repo_name,
        description=args.description or None,
        author=args.author or None,
        keep=tuple(args.keep),
    )


if __name__ == "__main__":
    main()
