---
type: task
status: done
priority: 2
created: 2026-01-29
tags: [refactor, architecture, cleanup]
---

# TASK-0017: Refactor codebase into proper module structure

## Problem

The codebase is a loose collection of scripts in the project root. There are two distinct programs:

1. **DSN Viewer/Logger** - `collect_rates.py` (57KB, 1626 lines monolith)
2. **Spacecraft Data Pipeline** - 4 standalone scripts with duplicated code

## Current State Analysis

### collect_rates.py Structure (from code analysis)

| Section | Lines | Purpose |
|---------|-------|---------|
| Config & Constants | 1-76 | API_URL, colors, symbols, global caches |
| Data Classes | 77-152 | SpacecraftRates, TimeSeriesObservation |
| Data Loading | 158-254 | Spacecraft/agencies/countries loading, flag lookup |
| Formatting Utils | 256-334 | format_rate, visible_width, pad_to_width |
| SQLite Layer | 340-432 | init_database, insert_observations, get_db_stats |
| XML Parsing | 436-575 | parse_xml_content, parse_xml_timeseries |
| Display/Rendering | 577-1059 | format_dish_block, display_dsn_data |
| Live Collection | 1061-1228 | collect_live, fetch_dsn_data |
| Output Generation | 1235-1315 | save_json, save_timeseries_csv, generate_cpp_header |
| CLI & Commands | 1318-1626 | main(), cmd_live, cmd_export_rates, cmd_archive |

**Issues:**
- Code duplication between `display_dsn_data()` (198 lines) and `format_dish_block()` (181 lines)
- Global state via `_agencies_cache` and `_countries_cache`
- `collect_live()` has 11 parameters

### Pipeline Tools (duplicated code)

| Script | Lines | Purpose |
|--------|-------|---------|
| spacecraft_extract.py | 292 | PDF extraction with Camelot |
| spacecraft_build.py | 280 | Build spacecraft.json |
| spacecraft_master.py | 292 | Build master reference |
| archive_diff.py | 115 | Compare archives |

**Duplicated functions:**
- `derive_display_name()` - spacecraft_build.py:89-127, spacecraft_master.py:226-244
- `parse_agencies()` - spacecraft_build.py:16-27, spacecraft_master.py:80-92
- `load_json()` - similar patterns in all 4 scripts

## Proposed Structure

```
DSN-Chronicle/
├── dsn_chronicle/                  # Main package
│   ├── __init__.py
│   ├── cli.py                      # Entry point, argparse
│   ├── core/                       # Data structures & config
│   │   ├── models.py               # SpacecraftRates, TimeSeriesObservation
│   │   └── config.py               # API_URL, COLORS, constants
│   ├── data/                       # Data loading
│   │   ├── loaders.py              # load_spacecraft, load_agencies, load_countries
│   │   └── flags.py                # get_spacecraft_flag
│   ├── api/                        # DSN API
│   │   ├── client.py               # fetch_dsn_data
│   │   └── parser.py               # XML parsing
│   ├── storage/                    # SQLite
│   │   └── database.py
│   ├── display/                    # Terminal output
│   │   ├── formatting.py           # format_rate, visible_width
│   │   ├── colors.py               # ANSI codes
│   │   └── renderer.py             # display_dsn_data, format_dish_block
│   ├── collector/
│   │   └── live.py                 # collect_live
│   └── export/
│       └── writers.py              # save_json, save_csv, generate_cpp_header
│
├── tools/                          # Pipeline tools
│   ├── common.py                   # Shared: derive_display_name, parse_agencies
│   ├── spacecraft_extract.py
│   ├── spacecraft_build.py
│   ├── spacecraft_master.py
│   └── archive_diff.py
│
├── data/                           # JSON data (unchanged)
├── archive/                        # Mission archives (unchanged)
└── collect_rates.py                # Backwards-compatible wrapper
```

## Implementation Phases

1. **Create package structure** - directories and `__init__.py` files
2. **Extract core** - models.py, config.py
3. **Extract data layer** - loaders.py, flags.py
4. **Extract API layer** - client.py, parser.py
5. **Extract storage** - database.py
6. **Extract display** - formatting.py, colors.py, renderer.py
7. **Extract collector/export** - live.py, writers.py
8. **Build CLI** - cli.py, `__main__.py`
9. **Extract pipeline utils** - tools/common.py, update pipeline scripts
10. **Create wrapper** - backwards-compatible collect_rates.py

## Acceptance Criteria

- [x] Create `dsn_chronicle/` package structure
- [x] Extract all sections from collect_rates.py to modules
- [x] Move pipeline scripts to `pipeline/scripts/`
- [x] Create entry point (`python -m dsn_chronicle`)
- [x] All commands work: live, export-rates, export-csv, archive
- [x] Default command (`live -H -c`) when run without args

## Deviations from Plan

- Pipeline scripts live in `pipeline/scripts/` instead of `tools/`
- No backwards-compatible `collect_rates.py` wrapper (not needed — `python -m dsn_chronicle` is the entry point)

## Verification

After each phase:
```bash
python collect_rates.py live -c -H
```

Final verification:
```bash
python collect_rates.py live -c           # Old entry point
python -m dsn_chronicle live -c           # New entry point
python collect_rates.py export-rates      # Export works
python tools/spacecraft_build.py --dry-run
```

## Related

- [[ADR-0002]] - Package & module structure decision record
- [[TASK-0015]] - CLI config file (could be part of this refactor)
