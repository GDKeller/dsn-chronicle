---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0030: Design expanded database schema for full XML archival

Design the new SQLite schema to store all attributes from the DSN XML snapshots.
The current `observations` table only captures `(timestamp, spacecraft, direction,
signal_type, rate_bps)`. The new schema needs tables/columns for:

- **Snapshots**: top-level timestamp per fetch
- **Stations**: name, friendlyName, timeUTC, timeZoneOffset
- **Dishes**: name, azimuth, elevation, windSpeed, isMSPA, isArray, isDDOR, activity
- **Signals**: all current fields plus active, frequency, band, power, spacecraftID
- **Targets**: name, id, uplegRange, downlegRange, rtlt

Decide on normalization level — one big table vs relational hierarchy
(snapshots → dishes → signals/targets). Consider query patterns for both the
existing TUI/export use cases and future analytical queries.

Output an ADR or update EPIC-0004 with the chosen schema.
