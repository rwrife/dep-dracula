"""Project scanning orchestration for dep-dracula."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

from .diff_engine import DependencyDiff, diff_declared_vs_used
from .import_extractor import extract_used_imports
from .pyproject_parser import parse_pyproject_file
from .requirements_parser import parse_requirements_file


_MANIFEST_FILENAMES = ("requirements.txt", "pyproject.toml")


class ScanResult(TypedDict):
    """Structured result for a project dependency scan."""

    project_root: Path
    manifests: list[Path]
    declared: set[str]
    used: set[str]
    diff: DependencyDiff


def detect_manifest_files(project_root: Path) -> list[Path]:
    """Return supported dependency manifests that exist under ``project_root``."""
    manifests: list[Path] = []

    for filename in _MANIFEST_FILENAMES:
        candidate = project_root / filename
        if candidate.is_file():
            manifests.append(candidate)

    return manifests


def _collect_declared_dependencies(manifests: list[Path]) -> set[str]:
    declared: set[str] = set()

    for manifest_path in manifests:
        if manifest_path.name == "requirements.txt":
            declared.update(parse_requirements_file(manifest_path))
            continue

        if manifest_path.name == "pyproject.toml":
            declared.update(parse_pyproject_file(manifest_path))

    return declared


def run_scan(path: str | Path) -> ScanResult:
    """Run a full dependency scan against ``path``."""
    project_root = Path(path).resolve()

    if not project_root.exists():
        raise FileNotFoundError(f"Path does not exist: {project_root}")

    manifests = detect_manifest_files(project_root)
    if not manifests:
        supported = ", ".join(_MANIFEST_FILENAMES)
        raise FileNotFoundError(
            f"No supported manifests found in {project_root}. Expected one of: {supported}"
        )

    declared = _collect_declared_dependencies(manifests)
    used = extract_used_imports(project_root)
    diff = diff_declared_vs_used(declared, used)

    return {
        "project_root": project_root,
        "manifests": manifests,
        "declared": declared,
        "used": used,
        "diff": diff,
    }
