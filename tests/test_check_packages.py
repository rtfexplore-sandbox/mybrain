"""Tests for scripts/check_packages.py, the approved-packages PR check."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_packages.py"
spec = importlib.util.spec_from_file_location("check_packages", SCRIPT)
check_packages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_packages)

ARCHITECTURE = """\
# Architecture

## Packages

Some words.

| Package | Used for | Kind |
|---|---|---|
| pytest | running the tests | development only |
| `Ruff` | lint | development only |
| uv_build | building | build backend |

Words after the table.

## Layout

| Package | Used for | Kind |
|---|---|---|
| not-in-packages-section | ignored | ignored |
"""

PYPROJECT = """\
[project]
name = "demo"
dependencies = []

[dependency-groups]
dev = ["pytest>=8", "ruff"]

[build-system]
requires = ["uv_build>=0.11,<0.12"]
"""


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text)
    return path


def test_approved_reads_first_column_of_packages_table_only(tmp_path):
    path = write(tmp_path, "architecture.md", ARCHITECTURE)
    assert check_packages.approved_packages(path) == {"pytest", "ruff", "uv-build"}


def test_declared_reads_dependencies_groups_and_build_requires(tmp_path):
    text = PYPROJECT.replace(
        "dependencies = []",
        "dependencies = [\"Some_Package[extra]>=1; python_version>'3'\"]",
    ).replace(
        'dev = ["pytest>=8", "ruff"]', 'dev = ["pytest>=8", {include-group = "x"}]'
    )
    text += '\n[project.optional-dependencies]\nfancy = ["other.pkg"]\n'
    path = write(tmp_path, "pyproject.toml", text)
    assert check_packages.declared_packages(path) == {
        "some-package",
        "pytest",
        "other-pkg",
        "uv-build",
    }


def test_passes_when_every_declared_package_is_approved(tmp_path, capsys):
    arch = write(tmp_path, "architecture.md", ARCHITECTURE)
    pyproject = write(tmp_path, "pyproject.toml", PYPROJECT)
    assert check_packages.main([str(pyproject), str(arch)]) == 0
    assert "approved" in capsys.readouterr().out


def test_fails_and_names_a_package_not_on_the_list(tmp_path, capsys):
    arch = write(tmp_path, "architecture.md", ARCHITECTURE)
    pyproject = write(
        tmp_path,
        "pyproject.toml",
        PYPROJECT.replace("dependencies = []", 'dependencies = ["requests"]'),
    )
    assert check_packages.main([str(pyproject), str(arch)]) == 1
    assert "requests" in capsys.readouterr().err


def test_fails_when_the_packages_table_is_missing(tmp_path):
    arch = write(tmp_path, "architecture.md", "# Architecture\n\nNo table.\n")
    with pytest.raises(check_packages.TableNotFound):
        check_packages.approved_packages(arch)


def test_the_real_repository_passes():
    root = SCRIPT.parent.parent
    args = [str(root / "pyproject.toml"), str(root / "input-docs" / "architecture.md")]
    assert check_packages.main(args) == 0
