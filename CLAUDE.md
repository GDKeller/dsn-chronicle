# DSN Chronicle

NASA Deep Space Network data collector and terminal UI viewer. Polls the DSN Now
XML API, stores observations in SQLite, and renders a live TUI showing spacecraft
communication rates across the three DSN complexes (Goldstone, Madrid, Canberra).

## Commands

```bash
# Install (editable, with dev deps)
pip install -e ".[dev]"

# Run live collector (default: horizontal + color)
dsn-chronicle
dsn-chronicle live -H -c

# Export data
dsn-chronicle export-rates       # JSON + C++ header from DB
dsn-chronicle export-csv          # Time-series CSV from DB

# Import archived XML
dsn-chronicle archive --dir ./xml_archive

# Tests
pytest

# Pipeline scripts (spacecraft data processing)
python pipeline/scripts/spacecraft_extract.py
python pipeline/scripts/spacecraft_build.py
python pipeline/scripts/spacecraft_master.py
```

## Architecture

```
dsn_chronicle/          # Installable package (entry point: cli.py)
  client/               # HTTP fetch + XML parsing (fetch.py, parser.py)
  collector/            # Live polling loop (live.py)
  core/                 # Config constants, data models (config.py, models.py)
  data/                 # Spacecraft/agency/country data loaders and flag lookup
  display/              # TUI renderer and formatting helpers
  export/               # JSON and C++ header writers
  storage/              # SQLite database operations
pipeline/               # Offline data processing (not part of installed package)
  scripts/              # Extraction, build, master scripts
  sources/              # Source PDFs (DSN mission lists)
  mission_set/          # Extracted JSON from PDFs
data/                   # Runtime data files (spacecraft.json, agencies.json, etc.)
tests/                  # Pytest suite with XML fixtures
docs/                   # Project documentation (tasks, planning, reference, resources)
```

## Key Files

- `dsn_chronicle/core/config.py` — All constants: API URL, default paths, symbols, box chars, colors
- `dsn_chronicle/core/models.py` — `SpacecraftRates` and `TimeSeriesObservation` dataclasses
- `dsn_chronicle/client/parser.py` — XML parsing; `extract_data_signals()` is the core filter
- `dsn_chronicle/storage/database.py` — SQLite schema, insert, stats, export
- `dsn_chronicle/display/renderer.py` — TUI table rendering per station/dish
- `data/spacecraft.json` — Master spacecraft metadata (callsign, name, agencies)

## Data Flow

1. `fetch.py` — HTTP GET from `https://eyes.nasa.gov/dsn/data/dsn.xml` with cache buster
2. `parser.py` — Parse XML into `TimeSeriesObservation` list (only `signalType="data"` with rate > 0)
3. `database.py` — INSERT OR IGNORE into `observations` table (deduped by timestamp+spacecraft+direction+signal_type+rate)
4. `renderer.py` — Parse same XML again for TUI display (stations -> dishes -> signals)

## Code Style

- Python 3.10+, type hints throughout
- `defusedxml` for all XML parsing (never `xml.etree`)
- No third-party HTTP libs — uses `urllib.request`
- Conventional Commits for git messages
- snake_case everywhere

## Testing

- `pytest` with XML fixtures in `tests/fixtures/`
- 54 tests covering: parser, models, flags, formatting, box drawing
- Run: `pytest` or `pytest -q`

## Gotchas

- Default data paths are relative (`./data/`), so run from project root
- The DSN API XML uses millisecond timestamps (divide by 1000 for epoch seconds)
- Spacecraft IDs in the XML are numeric callsign strings, not human names
- `UNIQUE` constraint on observations means duplicate inserts silently skip (INSERT OR IGNORE)
- The live TUI re-parses the raw XML bytes for display (separate from the timeseries parse)
- `pipeline/` scripts require the `[tools]` extra (`camelot-py`) — not needed for normal use

## Docs System

Uses a structured docs system with prefixed IDs (see `docs/reference/REFE-0001`):
- `TASK-NNNN` — Tasks / work items
- `EPIC-NNNN` — Epics grouping tasks
- `NOTE-NNNN` — Planning notes
- `ADR-NNNN` — Architecture decision records
- `REFE-NNNN` — Reference docs
- `RESO-NNNN` — External resources
