# PLAN — dep-dracula

## Scope

Build a language-aware CLI that detects **unused** (declared-but-not-imported)
and **phantom** (imported-but-not-declared) dependencies in a project.

In scope for v1:
- Python ecosystem: `requirements.txt`, `pyproject.toml` (PEP 621 + Poetry).
- Static import extraction from `.py` source via AST.
- A diff engine comparing declared vs. used sets.
- CLI with `scan` subcommand, human + JSON output, and a `--ci` exit-code mode.

In scope for v2 (post-M4):
- JavaScript ecosystem: `package.json` + `import`/`require` extraction.

## Tech Approach

- **Language:** Python 3.11+ (single dependency-light package).
- **Manifest parsing:** stdlib `tomllib` for TOML; simple line parser for
  `requirements.txt` (respecting `-r`, extras, and environment markers).
- **Import extraction:** Python `ast` module — walk `Import` / `ImportFrom`
  nodes; no code execution (safe on untrusted repos).
- **Name normalization:** map distribution names to import names via
  `importlib.metadata` `packages_distributions()` where available, plus a
  curated alias table (e.g. `PyYAML` → `yaml`, `beautifulsoup4` → `bs4`).
- **Diff engine:** set operations producing `unused`, `phantom`, `healthy`.
- **Output:** rich-free plain text by default; `--json` for machines.
- **CLI:** `argparse` (no heavy framework) to keep dep-dracula itself clean.
- **Testing:** `pytest` with fixture projects (a deliberately-messy sample repo).

## Milestones

- **M1** — Manifest parsers + import extractor with unit tests.
- **M2** — Diff engine + `scan` command producing human-readable report.
- **M3** — `--json` output and `--ci` mode (non-zero exit on findings).
- **M4** — JavaScript `package.json` + JS import extraction.
- **M5** — Alias/namespace edge cases + `--only unused|phantom` filters.

## Non-Goals

- **Not** a security scanner — we don't check CVEs or versions (that's other tools).
- **Not** an auto-remover in v1 — we report; humans decide what to delete.
- **Not** a runtime tracer — analysis is fully static, no execution.
- **Not** a lockfile resolver — we read declared manifests, not transitive graphs.
- **Not** a monorepo dependency-graph tool — single-package scans first.
