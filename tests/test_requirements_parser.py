from __future__ import annotations

from pathlib import Path

from dep_dracula.requirements_parser import parse_requirements_file


def test_parses_versions_extras_and_markers(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        "\n".join(
            [
                "requests==2.31.0",
                "urllib3>=2.0",
                "rich[markdown]",
                "typing_extensions; python_version < '3.11'",
            ]
        ),
        encoding="utf-8",
    )

    assert parse_requirements_file(requirements) == {
        "requests",
        "urllib3",
        "rich",
        "typing-extensions",
    }


def test_follows_relative_nested_include(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements.txt"
    nested = tmp_path / "nested.txt"

    requirements.write_text("-r nested.txt\n", encoding="utf-8")
    nested.write_text("PyYAML==6.0\n", encoding="utf-8")

    assert parse_requirements_file(requirements) == {"pyyaml"}


def test_ignores_comments_and_blank_lines(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        "\n".join(
            [
                "# top-level comment",
                "",
                "click==8.1.7  # inline comment",
                "",
                "   # spaced comment",
            ]
        ),
        encoding="utf-8",
    )

    assert parse_requirements_file(requirements) == {"click"}


def test_pep503_normalization(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("My_Pkg.Name==1.0\n", encoding="utf-8")

    assert parse_requirements_file(requirements) == {"my-pkg-name"}
