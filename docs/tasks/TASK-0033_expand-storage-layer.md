---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0033: Expand storage layer for full XML data

Implement the schema from TASK-0030 in `storage/database.py`:

- Create new tables alongside the existing `observations` table
- Add insert functions for the full-fidelity models from TASK-0031
- Add schema migration: detect old-format DB and add new tables without
  breaking the existing `observations` table
- Existing `init_database`, `insert_observations`, `get_unique_rates_from_db`,
  and `export_timeseries_from_db` must continue working as-is
