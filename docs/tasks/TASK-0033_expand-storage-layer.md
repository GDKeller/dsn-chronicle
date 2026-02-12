---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0030, TASK-0031]
---

# TASK-0033: Expand storage layer for full XML data

Implement the schema from TASK-0030 in `storage/database.py`, including table
creation, insert functions, migration, and performance tuning.

## Scope

### Table Creation
- Create all 5 `archive_*` tables alongside the existing `observations` table
- Apply schema from TASK-0030 (ADR-0003)

### Insert Functions
- `insert_snapshot(conn, snapshot: Snapshot, raw_xml: Optional[bytes]) -> Optional[int]`
  - Returns `snapshot_id` on success, `None` if duplicate timestamp (INSERT OR IGNORE)
  - Compresses `raw_xml` with `zlib.compress()` if provided
  - Inserts all stations, dishes, signals, targets in a single transaction
- All child inserts cascade from snapshot_id → dish_id

### Schema Migration
- Detect old-format DB (has `observations` but no `archive_*` tables)
- Add new tables without touching `observations`
- Safe to run on both fresh and existing databases

### Performance Configuration
- Enable WAL mode: `PRAGMA journal_mode = WAL`
- Set `PRAGMA synchronous = NORMAL`
- Enable foreign keys: `PRAGMA foreign_keys = ON`
- Apply PRAGMAs at connection time in `init_database()`

### Raw XML Support
- `zlib.compress(raw_bytes, level=6)` for storage
- `zlib.decompress()` utility for retrieval
- Approximately 70-85% compression ratio on DSN XML

## Backward Compatibility

These existing functions must continue working as-is:
- `init_database()`
- `insert_observations()`
- `get_unique_rates_from_db()`
- `export_timeseries_from_db()`

## Acceptance Criteria

- [ ] All 5 `archive_*` tables created with correct schema
- [ ] `insert_snapshot()` handles full Snapshot model in single transaction
- [ ] Duplicate snapshots (same timestamp) silently skipped via INSERT OR IGNORE
- [ ] Raw XML compressed and stored in `raw_xml_gz` column
- [ ] Migration works on existing DBs (adds tables, doesn't break `observations`)
- [ ] WAL mode and PRAGMAs enabled
- [ ] All existing database functions unchanged and working
- [ ] All existing pytest tests still pass
- [ ] New unit tests for insert/migration added (incremental testing)
