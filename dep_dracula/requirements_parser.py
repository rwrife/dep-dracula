"""Helpers for parsing Python requirements files."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Iterable


_NAME_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def normalize_distribution_name(name: str) -> str:
    """Return a PEP 503-normalized distribution name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _strip_inline_comment(line: str) -> str:
    """Strip comments from a requirements line."""
    if "#" not in line:
        return line
    return line.split("#", 1)[0]


def _parse_include_target(line: str) -> str | None:
    """Return include path if the line is a requirement include."""
    stripped = line.strip()
    if stripped.startswith("-r"):
        remainder = stripped[2:].strip()
        return remainder or None
    if stripped.startswith("--requirement"):
        remainder = stripped[len("--requirement") :].strip()
        return remainder or None
    return None


def _extract_requirement_name(requirement_line: str) -> str | None:
    cleaned = _strip_inline_comment(requirement_line).strip()
    if not cleaned or cleaned.startswith("-"):
        return None

    marker_free = cleaned.split(";", 1)[0].strip()
    extras_free = marker_free.split("[", 1)[0].strip()

    match = _NAME_RE.match(extras_free)
    if not match:
        return None

    return normalize_distribution_name(match.group(1))


def parse_requirements_file(path: str | Path, *, _seen: set[Path] | None = None) -> set[str]:
    """Parse requirements file (including nested -r includes) into normalized names."""
    requirements_path = Path(path).resolve()
    seen = _seen if _seen is not None else set()

    if requirements_path in seen:
        return set()

    seen.add(requirements_path)
    names: set[str] = set()

    for raw_line in requirements_path.read_text(encoding="utf-8").splitlines():
        candidate = _strip_inline_comment(raw_line).strip()
        if not candidate:
            continue

        include_target = _parse_include_target(candidate)
        if include_target is not None:
            include_path = (requirements_path.parent / include_target).resolve()
            names.update(parse_requirements_file(include_path, _seen=seen))
            continue

        parsed_name = _extract_requirement_name(candidate)
        if parsed_name:
            names.add(parsed_name)

    return names
