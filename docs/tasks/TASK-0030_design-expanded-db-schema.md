---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: []
---

# TASK-0030: Design expanded database schema for full XML archival

Design the new SQLite schema to store all attributes from the DSN XML snapshots.
The current `observations` table only captures `(timestamp, spacecraft, direction,
signal_type, rate_bps)`. The new schema needs tables for the full XML hierarchy.

## Approach

Hybrid normalized schema with 5 new `archive_`-prefixed tables alongside the
existing `observations` table (which remains untouched).

### Tables

- **`archive_snapshots`**: API timestamp (UNIQUE), `fetched_at`, `raw_xml_gz` BLOB
- **`archive_stations`**: name, friendlyName, timeUTC, timeZoneOffset; FK to snapshot
- **`archive_dishes`**: name, azimuth, elevation, windSpeed, MSPA/array/DDOR flags,
  activity; FK to snapshot, `station_name` TEXT for positional association
- **`archive_signals`**: direction, active, signalType, dataRate, frequency, band,
  power, spacecraft, spacecraftID; FK to dish
- **`archive_targets`**: name, id, uplegRange, downlegRange, rtlt; FK to dish

### Design Decisions to Resolve

- `windSpeed` must be `REAL NULL` (XML sends empty string for stowed dishes)
- Sentinel values (`-1` for ranges/rtlt, `99` for target.id): store as-is vs NULL
- Signal uniqueness within a dish: ordinal position vs composite key
  (duplicate identical signals exist in real data — e.g. DSS26/WIND)
- `station_name` TEXT on dishes vs `station_id` FK (positional association is simpler)

## Acceptance Criteria

- [ ] CREATE TABLE statements for all 5 `archive_*` tables with appropriate types
- [ ] UNIQUE constraints that handle known edge cases (duplicate signals, etc.)
- [ ] Indexes for common query patterns (by timestamp, dish name, spacecraft)
- [ ] `raw_xml_gz` BLOB column on snapshots for compressed XML storage
- [ ] `fetched_at` column separate from API `timestamp`
- [ ] Output as ADR (ADR-0003) documenting the schema decision and rationale
- [ ] All existing pytest tests still pass
