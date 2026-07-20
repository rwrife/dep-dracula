from __future__ import annotations

from importlib import metadata as importlib_metadata

from dep_dracula.diff_engine import diff_declared_vs_used


def test_diff_engine_classifies_unused_phantom_and_healthy_with_aliases() -> None:
    declared = {"Requests", "PyYAML", "beautifulsoup4", "unused-lib"}
    used = {"yaml", "requests", "bs4", "httpx"}

    result = diff_declared_vs_used(declared, used)

    assert result == {
        "unused": ["unused-lib"],
        "phantom": ["httpx"],
        "healthy": ["beautifulsoup4", "pyyaml", "requests"],
    }


def test_diff_engine_uses_importlib_packages_distributions_when_available(monkeypatch) -> None:
    monkeypatch.setattr(
        importlib_metadata,
        "packages_distributions",
        lambda: {
            "google": ["google-cloud-storage"],
            "PIL": ["Pillow"],
        },
    )

    declared = {"google-cloud-storage", "pillow"}
    used = {"google", "pil", "typer"}

    result = diff_declared_vs_used(declared, used)

    assert result == {
        "unused": [],
        "phantom": ["typer"],
        "healthy": ["google-cloud-storage", "pillow"],
    }


def test_diff_engine_is_resilient_if_packages_distributions_errors(monkeypatch) -> None:
    def _boom() -> dict[str, list[str]]:
        raise RuntimeError("metadata unavailable")

    monkeypatch.setattr(importlib_metadata, "packages_distributions", _boom)

    result = diff_declared_vs_used({"pyyaml", "requests"}, {"yaml", "requests"})

    assert result == {
        "unused": [],
        "phantom": [],
        "healthy": ["pyyaml", "requests"],
    }
