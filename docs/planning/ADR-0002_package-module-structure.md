---
type: adr
status: active
context_date: 2026-02-07
created: 2026-02-08
tags: [architecture, refactor, packaging]
---

# ADR-0002: Package & Module Structure

## Context

The codebase consisted of a single 1600-line monolith (`collect_rates.py`) handling all DSN live collection, display, storage, and export — plus four standalone pipeline scripts (`spacecraft_extract.py`, `spacecraft_build.py`, `spacecraft_master.py`, `archive_diff.py`) with duplicated utility code. Data files and PDF sources lived in a flat `data/` and `archive/` directory alongside everything else.

This made the project difficult to navigate, test in isolation, and extend.

## Considered Approaches

### Approach 1: Thin wrappers around monolith

Split CLI entry points but keep most logic in one file.

- Pros: Minimal churn, fast to implement
- Cons: Doesn't solve testability or readability

### Approach 2: Domain-based package with `tools/` directory (original plan)

Create `dsn_chronicle/` package with domain submodules. Move pipeline scripts to `tools/`. Keep `collect_rates.py` as a backwards-compatible wrapper.

- Pros: Clean separation, familiar layout
- Cons: `tools/` is generic; wrapper adds dead code to maintain

### Approach 3: Domain-based package with `pipeline/` directory (selected)

Same package decomposition, but group all spacecraft data pipeline work — scripts, source PDFs, extracted JSON, and output data — under a self-contained `pipeline/` directory. Drop the backwards-compat wrapper.

- Pros: Pipeline is fully self-contained; no orphan wrapper to maintain
- Cons: Deviates from original plan; `python -m dsn_chronicle` is the only entry point

## Decision

Adopt Approach 3. Decompose `collect_rates.py` into `dsn_chronicle/` with domain submodules, and consolidate all pipeline artifacts under `pipeline/`.

### `dsn_chronicle/` — installable Python package

| Module | Responsibility |
|--------|---------------|
| `cli.py` | Argparse, subcommand dispatch |
| `core/config.py` | Constants, paths, API URL |
| `core/models.py` | `SpacecraftRates`, `TimeSeriesObservation` |
| `data/loaders.py` | Load spacecraft/antenna JSON |
| `data/flags.py` | Country flag emoji lookup |
| `client/fetch.py` | HTTP fetch from DSN API |
| `client/parser.py` | XML parsing |
| `storage/database.py` | SQLite init, insert, query |
| `collector/live.py` | Live polling loop |
| `display/formatting.py` | Rate formatting, string utilities |
| `display/renderer.py` | TUI rendering (dish blocks, tables) |
| `export/writers.py` | JSON, CSV, C++ header output |

Entry point: `python -m dsn_chronicle` via `__main__.py`.

### `pipeline/` — spacecraft data pipeline

| Path | Contents |
|------|----------|
| `scripts/` | `spacecraft_extract.py`, `spacecraft_build.py`, `spacecraft_master.py`, `archive_diff.py`, `common.py` |
| `sources/` | Source PDFs (DSN Mission Contact Lists) |
| `extractions/` | Raw JSON extracted from PDFs |
| `mission_set/` | Intermediate per-table JSON |
| `spacecraft_list.csv` | Tabular spacecraft reference |
| `spacecraft_master.json` | Final merged spacecraft metadata |

Shared pipeline utilities (e.g. `derive_display_name`, `parse_agencies`) consolidated into `scripts/common.py`.

## Consequences

- `collect_rates.py` is deleted — no backwards-compatible wrapper
- `python -m dsn_chronicle` is the sole entry point (also supports `pyproject.toml` script entry)
- Pipeline is self-contained: running scripts, source data, and outputs all live under `pipeline/`
- Tests import from `dsn_chronicle.*` instead of the old monolith
- Adding new subcommands or display modes only touches the relevant submodule

## Related

- [[TASK-0017]] - Refactor into modules (done)
- [[TASK-0028]] - Update --help text for accuracy
