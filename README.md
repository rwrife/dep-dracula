# dep-dracula 🧛

> Hunt down unused and dead dependencies by cross-referencing manifests against the imports your code actually uses.

## Project Overview

**dep-dracula** is a command-line tool that finds dependencies declared in your
project manifests that are never actually imported or used in your source code.
It "drains" your dependency list of the dead weight — packages that bloat your
lockfile, slow installs, expand your attack surface, and confuse newcomers.

It works by building two sets:

1. **Declared** — every dependency listed in your manifest
   (`package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `go.mod`, …).
2. **Used** — every module/package name that actually appears in an `import`,
   `require`, or `use` statement across your source tree.

Anything **declared but never used** gets flagged as a vampire dependency 🧛.
Anything **used but never declared** gets flagged as a phantom (missing) dependency 👻.

## Motivation

Dependency lists rot silently. A package gets added for a spike, the spike gets
deleted, but the dependency stays forever. Multiply that across a few years and a
few contributors and you get:

- Slower `npm install` / `pip install` / `cargo build`
- A bigger supply-chain attack surface than you actually need
- Lockfile churn and phantom security alerts for code you never run
- New contributors unsure which deps matter

`dep-dracula` makes the cleanup a 5-second command instead of an afternoon of
manual archaeology.

## Use Cases

- **Pre-release hygiene** — run before cutting a release to trim dead deps.
- **CI gate** — fail the build if a newly-declared dependency is never imported.
- **Onboarding audits** — understand what a legacy project actually depends on.
- **Security triage** — shrink the dependency surface to reduce CVE noise.
- **Monorepo cleanup** — sweep many packages at once for unused declarations.

## How to Use

> ⚠️ Status: early scaffolding. The CLI below describes the target UX; see
> [Current Status](#current-status--next-milestones).

```bash
# Install (target)
pipx install dep-dracula        # Python ecosystem
# or
npm install -g dep-dracula      # JS ecosystem

# Scan the current project
dep-dracula scan .

# Scan and fail on any unused dependency (CI mode)
dep-dracula scan . --ci

# Emit machine-readable results
dep-dracula scan . --json > report.json

# Only report unused (skip missing/phantom detection)
dep-dracula scan . --only unused
```

## Example Commands & Workflows

```bash
# Basic run
$ dep-dracula scan .
Scanning 214 source files across 1 manifest (requirements.txt)...

🧛 Unused dependencies (declared, never imported):
  - colorama        (last touched: never in src/)
  - six             (declared, no import found)

👻 Phantom dependencies (imported, never declared):
  - httpx           (imported in src/client.py:4)

Summary: 2 unused, 1 phantom, 41 healthy.
```

```yaml
# .github/workflows/deps.yml — CI gate example with machine-readable output
name: dep-audit
on: [pull_request]
jobs:
  dracula:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pipx install dep-dracula
      - name: Generate dependency report (JSON)
        run: dep-dracula scan . --json > dep-dracula-report.json
      - name: Fail build if unused/phantom deps are found
        run: dep-dracula scan . --ci
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: dep-dracula-report
          path: dep-dracula-report.json
```

## Current Status / Next Milestones

**Status:** 🌱 Bootstrapping — repo scaffolded with docs and a backlog of issues.

Next milestones:

1. **M1 — Python manifest + import parser** (`requirements.txt`, `pyproject.toml`).
2. **M2 — Unused/phantom diff engine + CLI `scan` command.**
3. **M3 — JSON output + CI mode (`--ci` non-zero exit).**
4. **M4 — JavaScript ecosystem support (`package.json`).**
5. **M5 — Import-alias & namespace-package edge-case handling.**

See [PLAN.md](./PLAN.md) for scope, tech approach, and non-goals, and the
[issue tracker](https://github.com/rwrife/dep-dracula/issues) for the actionable backlog.
