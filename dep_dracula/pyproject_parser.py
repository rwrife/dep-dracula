"""Helpers for parsing dependency declarations from pyproject.toml."""

from __future__ import annotations

from pathlib import Path
import re
import tomllib

from .requirements_parser import normalize_distribution_name


_NAME_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def _extract_requirement_name(requirement_spec: str) -> str | None:
    cleaned = requirement_spec.strip()
    if not cleaned:
        return None

    marker_free = cleaned.split(";", 1)[0].strip()
    extras_free = marker_free.split("[", 1)[0].strip()

    match = _NAME_RE.match(extras_free)
    if not match:
        return None

    return normalize_distribution_name(match.group(1))


def _iter_pep621_specs(pyproject_data: dict) -> list[str]:
    project = pyproject_data.get("project")
    if not isinstance(project, dict):
        return []

    specs: list[str] = []

    dependencies = project.get("dependencies")
    if isinstance(dependencies, list):
        specs.extend(dep for dep in dependencies if isinstance(dep, str))

    optional_dependencies = project.get("optional-dependencies")
    if isinstance(optional_dependencies, dict):
        for deps in optional_dependencies.values():
            if isinstance(deps, list):
                specs.extend(dep for dep in deps if isinstance(dep, str))

    return specs


def _extract_poetry_dependencies(pyproject_data: dict) -> set[str]:
    tool = pyproject_data.get("tool")
    if not isinstance(tool, dict):
        return set()

    poetry = tool.get("poetry")
    if not isinstance(poetry, dict):
        return set()

    dependencies = poetry.get("dependencies")
    if not isinstance(dependencies, dict):
        return set()

    names: set[str] = set()
    for dep_name in dependencies:
        if not isinstance(dep_name, str):
            continue
        if dep_name.lower() == "python":
            continue
        names.add(normalize_distribution_name(dep_name))

    return names


def parse_pyproject_file(path: str | Path) -> set[str]:
    """Parse pyproject.toml dependency declarations into normalized names."""
    pyproject_path = Path(path)
    pyproject_data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    names: set[str] = set()

    for spec in _iter_pep621_specs(pyproject_data):
        parsed_name = _extract_requirement_name(spec)
        if parsed_name:
            names.add(parsed_name)

    names.update(_extract_poetry_dependencies(pyproject_data))

    return names
