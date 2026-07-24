"""Command-line interface for dep-dracula."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .scan import ScanResult, run_scan


def _format_group(title: str, items: list[str], empty_message: str) -> list[str]:
    lines = [f"{title} ({len(items)}):"]
    if items:
        lines.extend(f"  - {item}" for item in items)
    else:
        lines.append(f"  {empty_message}")
    return lines


def format_human_report(result: ScanResult) -> str:
    """Render scan output as a grouped, human-readable report."""
    manifest_names = ", ".join(path.name for path in result["manifests"])
    diff = result["diff"]

    lines: list[str] = [
        f"Scanned: {result['project_root']}",
        f"Detected manifests: {manifest_names}",
        "",
    ]

    lines.extend(
        _format_group(
            "Unused dependencies (declared, never imported)",
            diff["unused"],
            "None 🎉",
        )
    )
    lines.append("")

    lines.extend(
        _format_group(
            "Phantom dependencies (imported, never declared)",
            diff["phantom"],
            "None 🎉",
        )
    )
    lines.append("")

    lines.extend(
        _format_group(
            "Healthy dependencies (declared and used)",
            diff["healthy"],
            "None",
        )
    )
    lines.append("")

    lines.append(
        "Summary: "
        f"{len(diff['unused'])} unused, "
        f"{len(diff['phantom'])} phantom, "
        f"{len(diff['healthy'])} healthy."
    )

    return "\n".join(lines)


def format_json_report(result: ScanResult) -> str:
    """Render scan output as machine-readable JSON."""
    diff = result["diff"]
    payload = {
        "project_root": str(result["project_root"]),
        "manifests": [str(path) for path in result["manifests"]],
        "unused": diff["unused"],
        "phantom": diff["phantom"],
        "healthy": diff["healthy"],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dep-dracula")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser(
        "scan",
        help="scan a project for unused and phantom dependencies",
    )
    scan_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="project path to scan (default: current directory)",
    )
    scan_parser.add_argument(
        "--json",
        action="store_true",
        help="emit machine-readable JSON",
    )
    scan_parser.add_argument(
        "--ci",
        action="store_true",
        help="exit with code 1 when unused or phantom dependencies are found",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for dep-dracula."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command != "scan":
        parser.error(f"Unknown command: {args.command}")

    try:
        result = run_scan(Path(args.path))
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(format_json_report(result))
    else:
        print(format_human_report(result))

    has_findings = bool(result["diff"]["unused"] or result["diff"]["phantom"])
    if args.ci and has_findings:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
