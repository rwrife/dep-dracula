"""Declared-vs-used dependency diffing helpers."""

from __future__ import annotations

from collections.abc import Collection
from importlib import metadata as importlib_metadata
from typing import TypedDict

from .requirements_parser import normalize_distribution_name


class DependencyDiff(TypedDict):
    """Dependency classification buckets."""

    unused: list[str]
    phantom: list[str]
    healthy: list[str]


# Curated alias map where distribution name and import top-level differ.
_CURATED_DISTRIBUTION_IMPORT_ALIASES: dict[str, str] = {
    "pyyaml": "yaml",
    "beautifulsoup4": "bs4",
}


def _normalize_import_name(import_name: str) -> str:
    top_level = import_name.strip().split(".", 1)[0]
    return top_level.replace("-", "_").lower()


def _metadata_distribution_import_aliases() -> dict[str, set[str]]:
    aliases: dict[str, set[str]] = {}

    packages_distributions = getattr(importlib_metadata, "packages_distributions", None)
    if packages_distributions is None:
        return aliases

    try:
        package_to_distributions = packages_distributions() or {}
    except Exception:
        return aliases

    for package_name, distribution_names in package_to_distributions.items():
        if not isinstance(package_name, str):
            continue

        normalized_package_name = _normalize_import_name(package_name)
        if not normalized_package_name:
            continue

        if not isinstance(distribution_names, list):
            continue

        for distribution_name in distribution_names:
            if not isinstance(distribution_name, str):
                continue
            normalized_distribution_name = normalize_distribution_name(distribution_name)
            aliases.setdefault(normalized_distribution_name, set()).add(normalized_package_name)

    return aliases


def _candidate_import_names(
    distribution_name: str,
    metadata_aliases: dict[str, set[str]],
    extra_aliases: dict[str, str],
) -> set[str]:
    candidates: set[str] = set()

    normalized_distribution_name = normalize_distribution_name(distribution_name)
    candidates.add(_normalize_import_name(normalized_distribution_name))

    curated_alias = _CURATED_DISTRIBUTION_IMPORT_ALIASES.get(normalized_distribution_name)
    if curated_alias:
        candidates.add(_normalize_import_name(curated_alias))

    extra_alias = extra_aliases.get(normalized_distribution_name)
    if extra_alias:
        candidates.add(_normalize_import_name(extra_alias))

    candidates.update(metadata_aliases.get(normalized_distribution_name, set()))
    return candidates


def diff_declared_vs_used(
    declared_distributions: Collection[str],
    used_imports: Collection[str],
    *,
    distribution_import_aliases: dict[str, str] | None = None,
) -> DependencyDiff:
    """Classify dependencies into ``unused``, ``phantom``, and ``healthy``.

    Args:
        declared_distributions: Dependency distribution names from manifests.
        used_imports: Top-level imports observed in source.
        distribution_import_aliases: Optional additional distribution->import aliases.
    """

    normalized_declared = sorted(
        {
            normalize_distribution_name(distribution)
            for distribution in declared_distributions
            if distribution.strip()
        }
    )
    normalized_used = {
        _normalize_import_name(import_name) for import_name in used_imports if import_name.strip()
    }

    metadata_aliases = _metadata_distribution_import_aliases()
    extra_aliases = {
        normalize_distribution_name(distribution): _normalize_import_name(import_name)
        for distribution, import_name in (distribution_import_aliases or {}).items()
    }

    healthy: list[str] = []
    unused: list[str] = []
    provided_imports: set[str] = set()

    for distribution_name in normalized_declared:
        candidate_import_names = _candidate_import_names(
            distribution_name,
            metadata_aliases,
            extra_aliases,
        )
        provided_imports.update(candidate_import_names)

        if normalized_used.intersection(candidate_import_names):
            healthy.append(distribution_name)
        else:
            unused.append(distribution_name)

    phantom = sorted(normalized_used - provided_imports)

    return {
        "unused": unused,
        "phantom": phantom,
        "healthy": healthy,
    }
