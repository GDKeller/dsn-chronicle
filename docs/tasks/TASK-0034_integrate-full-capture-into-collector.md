---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0032, TASK-0033]
---

# TASK-0034: Integrate full XML capture into the live collector

Update `collector/live.py` to use the new full-fidelity parser and storage
functions during the polling loop. Each fetched XML snapshot should be stored in
its entirety in the expanded schema.

## Changes to Polling Loop

Each poll cycle should:

1. Fetch XML bytes (existing `fetch_dsn_data()`)
2. Parse for timeseries observations (existing path — `parse_xml_timeseries()`)
3. Insert into `observations` table (existing path — `insert_observations()`)
4. **NEW**: Parse full snapshot (`parse_xml_full()`)
5. **NEW**: Insert full snapshot (`insert_snapshot()`, passing raw XML bytes)
6. Display TUI (existing path — `display_dsn_data()`)

Steps 2-3 and 4-5 are independent and can happen in either order. The key
constraint is that a single fetch provides the bytes for all paths.

## CLI Flag

Add `--no-raw-xml` flag to `dsn-chronicle live`:
- When set, pass `raw_xml=None` to `insert_snapshot()` (skip blob storage)
- Default: raw XML is stored compressed

## Error Handling

- If the full-fidelity insert fails, log a warning but do NOT crash the collector
- The existing timeseries path and TUI display must continue regardless
- Archival insert failures should not affect the main collection loop

## Backward Compatibility

- The existing timeseries insert path remains active
- The existing `observations` table continues to be populated
- TUI display behavior is unchanged
- All existing CLI flags continue to work

## Acceptance Criteria

- [ ] Full snapshot stored on every poll cycle
- [ ] Raw XML stored by default, skipped with `--no-raw-xml`
- [ ] Existing timeseries + display paths unaffected
- [ ] Archival insert failures logged but don't crash collector
- [ ] `--no-raw-xml` flag added to CLI
- [ ] All existing pytest tests still pass
