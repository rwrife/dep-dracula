from __future__ import annotations

from pathlib import Path

from dep_dracula.pyproject_parser import parse_pyproject_file


def test_parses_pep621_dependencies_and_optional_groups(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
name = "sample"
version = "0.1.0"
dependencies = [
  "Requests>=2.31",
  "typing_extensions; python_version < '3.11'",
]

[project.optional-dependencies]
dev = ["PyYAML>=6.0", "rich[markdown]>=13"]
""".strip()
        + "\n",
        encoding="utf-8",
    )

    assert parse_pyproject_file(pyproject) == {
        "requests",
        "typing-extensions",
        "pyyaml",
        "rich",
    }


def test_parses_poetry_dependencies_excluding_python(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[tool.poetry]
name = "sample"
version = "0.1.0"

[tool.poetry.dependencies]
python = "^3.11"
Django = "^5.0"
typing_extensions = "^4.12"
"my.pkg_name" = ">=1.0"
""".strip()
        + "\n",
        encoding="utf-8",
    )

    assert parse_pyproject_file(pyproject) == {
        "django",
        "typing-extensions",
        "my-pkg-name",
    }


def test_gracefully_handles_pyproject_without_supported_sections(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
""".strip()
        + "\n",
        encoding="utf-8",
    )

    assert parse_pyproject_file(pyproject) == set()
