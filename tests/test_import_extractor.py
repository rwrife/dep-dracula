from __future__ import annotations

from pathlib import Path

import pytest

from dep_dracula.import_extractor import extract_used_imports


def test_extracts_top_level_imports_and_skips_relative_and_stdlib(tmp_path: Path) -> None:
    project = tmp_path / "src"
    package = project / "app"
    package.mkdir(parents=True)

    (package / "module.py").write_text(
        "\n".join(
            [
                "import requests",
                "import google.cloud.storage",
                "from pandas.io import json",
                "from .local import helper",
                "from ..shared import util",
                "import os",
                "from urllib.parse import urlparse",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    assert extract_used_imports(project) == {"requests", "google", "pandas"}


def test_skips_syntax_error_files_with_warning(tmp_path: Path) -> None:
    project = tmp_path / "src"
    project.mkdir()

    (project / "good.py").write_text("import rich\n", encoding="utf-8")
    (project / "broken.py").write_text("from package import\n", encoding="utf-8")

    with pytest.warns(UserWarning, match=r"Skipping .*broken.py"):
        used = extract_used_imports(project)

    assert used == {"rich"}


def test_never_executes_target_code(tmp_path: Path) -> None:
    project = tmp_path / "src"
    project.mkdir()
    sentinel = tmp_path / "executed.txt"

    (project / "unsafe.py").write_text(
        "\n".join(
            [
                "import httpx",
                f"open({str(sentinel)!r}, 'w', encoding='utf-8').write('boom')",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    assert extract_used_imports(project) == {"httpx"}
    assert not sentinel.exists()
