from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys


def _venv_executable(venv_dir: Path, name: str) -> Path:
    if sys.platform == "win32":
        return venv_dir / "Scripts" / f"{name}.exe"
    return venv_dir / "bin" / name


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


def _write_clean_fixture_project(project_root: Path) -> None:
    project_root.mkdir()

    (project_root / "requirements.txt").write_text(
        "\n".join(
            [
                "requests==2.31.0",
                "httpx==0.27.0",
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


def test_cli_scan_outputs_grouped_human_report(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    completed = subprocess.run(
        [sys.executable, "-m", "dep_dracula", "scan", str(project_root)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0
    assert "Detected manifests: requirements.txt, pyproject.toml" in completed.stdout
    assert "Unused dependencies (declared, never imported) (1):" in completed.stdout
    assert "  - unused-lib" in completed.stdout
    assert "Phantom dependencies (imported, never declared) (1):" in completed.stdout
    assert "  - httpx" in completed.stdout
    assert "Healthy dependencies (declared and used) (2):" in completed.stdout
    assert "Summary: 1 unused, 1 phantom, 2 healthy." in completed.stdout


def test_cli_scan_json_emits_expected_shape(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    completed = subprocess.run(
        [sys.executable, "-m", "dep_dracula", "scan", str(project_root), "--json"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0

    payload = json.loads(completed.stdout)
    assert payload["unused"] == ["unused-lib"]
    assert payload["phantom"] == ["httpx"]
    assert payload["healthy"] == ["pyyaml", "requests"]
    assert isinstance(payload["project_root"], str)
    assert isinstance(payload["manifests"], list)


def test_cli_scan_ci_returns_nonzero_when_findings_exist(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    completed = subprocess.run(
        [sys.executable, "-m", "dep_dracula", "scan", str(project_root), "--ci"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 1


def test_cli_scan_ci_returns_zero_when_no_findings(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_clean_fixture_project(project_root)

    completed = subprocess.run(
        [sys.executable, "-m", "dep_dracula", "scan", str(project_root), "--ci"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0


def test_cli_scan_json_and_ci_compose(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "dep_dracula",
            "scan",
            str(project_root),
            "--json",
            "--ci",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 1
    payload = json.loads(completed.stdout)
    assert payload["unused"] == ["unused-lib"]
    assert payload["phantom"] == ["httpx"]
    assert payload["healthy"] == ["pyyaml", "requests"]


def test_console_script_scan_works_from_installed_entrypoint(tmp_path: Path) -> None:
    project_root = tmp_path / "fixture"
    _write_fixture_project(project_root)

    repo_root = Path(__file__).resolve().parents[1]
    venv_dir = tmp_path / "runner-venv"

    subprocess.run(
        [sys.executable, "-m", "venv", str(venv_dir)],
        check=True,
        capture_output=True,
        text=True,
    )

    runner_python = _venv_executable(venv_dir, "python")
    dep_dracula_bin = _venv_executable(venv_dir, "dep-dracula")

    subprocess.run(
        [str(runner_python), "-m", "pip", "install", "-e", str(repo_root)],
        check=True,
        capture_output=True,
        text=True,
    )

    completed = subprocess.run(
        [str(dep_dracula_bin), "scan", str(project_root)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0
    assert "Detected manifests: requirements.txt, pyproject.toml" in completed.stdout
    assert "Summary: 1 unused, 1 phantom, 2 healthy." in completed.stdout


def test_cli_scan_returns_error_when_no_supported_manifest(tmp_path: Path) -> None:
    empty_project = tmp_path / "empty"
    empty_project.mkdir()
    (empty_project / "app.py").write_text("import requests\n", encoding="utf-8")

    completed = subprocess.run(
        [sys.executable, "-m", "dep_dracula", "scan", str(empty_project)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 2
    assert "No supported manifests found" in completed.stderr
