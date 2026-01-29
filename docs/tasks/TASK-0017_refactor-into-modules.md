---
type: task
status: backlog
priority: 2
created: 2026-01-29
tags: [refactor, architecture, cleanup]
---

# TASK-0017: Refactor codebase into proper module structure

## Problem

The codebase is currently a loose collection of scripts in the project root. There are two distinct programs with different purposes:

1. **DSN Viewer/Logger** - Live display and data collection from DSN API
2. **Spacecraft Data Pipeline** - Extract and format mission data from NASA PDFs

Current state:
```
/
├── collect_rates.py      # 57KB monolith - viewer, logger, API, DB, display
├── spacecraft_extract.py # PDF extraction
├── spacecraft_build.py   # Build spacecraft.json
├── spacecraft_master.py  # Build master reference
├── archive_diff.py       # Compare archives
└── data/                 # JSON data files
```

## Proposed Structure

```
/
├── dsn_chronicle/              # Main package
│   ├── __init__.py
│   ├── cli.py                  # Entry point, argument parsing
│   ├── viewer/                 # DSN viewer module
│   │   ├── __init__.py
│   │   ├── display.py          # Terminal display formatting
│   │   ├── api.py              # DSN API client
│   │   └── db.py               # SQLite storage
│   ├── models/                 # Shared data models
│   │   ├── __init__.py
│   │   ├── spacecraft.py       # Spacecraft data classes
│   │   └── signal.py           # Signal/rate data classes
│   └── data/                   # Data loading utilities
│       ├── __init__.py
│       └── loaders.py          # JSON data loaders with caching
│
├── tools/                      # Standalone pipeline tools
│   ├── spacecraft_extract.py   # PDF extraction
│   ├── spacecraft_build.py     # Build spacecraft.json
│   ├── spacecraft_master.py    # Build master reference
│   └── archive_diff.py         # Compare archives
│
├── data/                       # JSON data files (unchanged)
│   ├── spacecraft.json
│   ├── agencies.json
│   ├── countries.json
│   └── ...
│
└── archive/                    # Mission archives (unchanged)
```

## Key Refactoring Goals

### 1. Split collect_rates.py (~57KB)

Current monolith contains:
- CLI argument parsing
- DSN API client and XML parsing
- Signal/rate data processing
- SQLite database operations
- Terminal display formatting (colors, layout, alignment)
- Spacecraft data loading
- Flag emoji handling

Split into focused modules:
- `viewer/api.py` - DSN API client, XML parsing
- `viewer/display.py` - Terminal formatting, colors, layout
- `viewer/db.py` - SQLite operations
- `data/loaders.py` - JSON loading with caching
- `cli.py` - Entry point and argument parsing

### 2. Move pipeline tools to /tools

These are standalone CLI tools, not part of the main application:
- `spacecraft_extract.py`
- `spacecraft_build.py`
- `spacecraft_master.py`
- `archive_diff.py`

### 3. Create shared data models

Type-safe data classes for:
- Spacecraft (callsign, fullName, displayName, agencies)
- Signal (type, rate, direction)
- Antenna/Station data

## Acceptance Criteria

- [ ] Create `dsn_chronicle/` package structure
- [ ] Extract display logic from collect_rates.py
- [ ] Extract API client from collect_rates.py
- [ ] Extract DB operations from collect_rates.py
- [ ] Extract data loaders with caching
- [ ] Move pipeline scripts to `tools/`
- [ ] Create entry point (dsn-chronicle command or python -m dsn_chronicle)
- [ ] All existing functionality preserved
- [ ] Tests pass (if any exist)

## Migration Notes

- Maintain backward compatibility during transition
- Could keep `collect_rates.py` as a thin wrapper initially
- Consider pyproject.toml for proper package setup

## Benefits

- Clearer separation of concerns
- Easier to test individual components
- Easier to extend (e.g., web UI, different output formats)
- Professional project structure
- Potential for packaging/distribution

## Related

- [[TASK-0015]] - CLI config file (could be part of this refactor)
