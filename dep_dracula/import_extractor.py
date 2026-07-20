"""Static extraction of used imports from Python source."""

from __future__ import annotations

import ast
from pathlib import Path
import sys
import warnings

_STDLIB_MODULES = set(sys.stdlib_module_names)


def _top_level_name(dotted_name: str | None) -> str | None:
    if not dotted_name:
        return None
    return dotted_name.split(".", 1)[0]


def _iter_python_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix == ".py" else []
    return sorted(path for path in target.rglob("*.py") if path.is_file())


def extract_used_imports(path: str | Path) -> set[str]:
    """Collect non-stdlib top-level imports from Python files under ``path``.

    The extraction is static (AST-only): source files are parsed, never executed.
    Relative imports (``from . import ...``) are ignored.
    """

    target_path = Path(path)
    used: set[str] = set()

    for source_file in _iter_python_files(target_path):
        try:
            source_text = source_file.read_text(encoding="utf-8")
            tree = ast.parse(source_text, filename=str(source_file))
        except (SyntaxError, UnicodeDecodeError) as exc:
            warnings.warn(
                f"Skipping {source_file}: {exc}",
                UserWarning,
                stacklevel=2,
            )
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for imported in node.names:
                    top_level = _top_level_name(imported.name)
                    if top_level and top_level not in _STDLIB_MODULES:
                        used.add(top_level)
                continue

            if isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue
                top_level = _top_level_name(node.module)
                if top_level and top_level not in _STDLIB_MODULES:
                    used.add(top_level)

    return used
