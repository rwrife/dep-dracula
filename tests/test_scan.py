from __future__ import annotations

from pathlib import Path

from dep_dracula.scan import detect_manifest_files, run_scan


def _write_fixture_project(project_root: Path) -> None:
    project_root.mkdir()

    (project_root / "requirements.txt").write_text(
        "\n".join(
            [
                "requests==2.31.0",
                "unused-lib==0.1.0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    (project_root / "pyproject.toml").write_text(
        """
[project]
name = "fixture"
version = "0.1.0"
dependencies = ["PyYAML>=6.0"]
""".strip()
        + "\n",
        encoding="utf-8",
    )

    src_dir = project_root / "src"
    src_dir.mkdir()
    (src_dir / "app.py").write_text(
        "\n".join(
            [
                "import requests",
                "import yaml",
                "import httpx",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def test_detect_manifest_files_finds_requirements_and_pyproject(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    manifests = detect_manifest_files(project_root)

    assert [path.name for path in manifests] == ["requirements.txt", "pyproject.toml"]


def test_run_scan_reports_expected_diff(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    result = run_scan(project_root)

    assert result["declared"] == {"requests", "unused-lib", "pyyaml"}
    assert result["used"] == {"requests", "yaml", "httpx"}
    assert result["diff"] == {
        "unused": ["unused-lib"],
        "phantom": ["httpx"],
        "healthy": ["pyyaml", "requests"],
    }
