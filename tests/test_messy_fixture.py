from __future__ import annotations

from pathlib import Path

from dep_dracula.scan import detect_manifest_files, run_scan


FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "messy-project"


def test_messy_fixture_has_supported_manifest() -> None:
    manifests = detect_manifest_files(FIXTURE_ROOT)

    assert [manifest.name for manifest in manifests] == ["requirements.txt"]


def test_messy_fixture_scan_detects_unused_and_phantom_dependencies() -> None:
    result = run_scan(FIXTURE_ROOT)
    diff = result["diff"]

    assert result["declared"] == {"requests", "pyyaml", "unused-lib"}
    assert result["used"] == {"requests", "yaml", "httpx"}

    assert "unused-lib" in diff["unused"]
    assert "httpx" in diff["phantom"]

    assert "requests" in diff["healthy"]
    assert "pyyaml" in diff["healthy"]

    assert "requests" not in diff["unused"]
    assert "requests" not in diff["phantom"]
    assert "pyyaml" not in diff["unused"]
    assert "pyyaml" not in diff["phantom"]
