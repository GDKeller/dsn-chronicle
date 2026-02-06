---
type: task
status: done
priority: 2
created: 2026-02-05
tags: [dsn, antennas, data-source, display]
---

# TASK-0023: Add static reference list of all DSN antennas

## Description

Create a static reference list of all DSN antennas to ensure complete display regardless of API activity state.

### Problem

The DSN API XML does not return information for antennas that are completely idle. It only includes antennas that are:
- Actively communicating with spacecraft
- Active but not currently sending/receiving signals

This causes antennas to appear and disappear in the display based on activity state.

### Solution

Maintain a reference data file with all known DSN antennas. Always render all antennas, merging API data onto the static list.

## Acceptance Criteria

- [x] Create reference data file with all DSN antennas (per complex)
- [x] Include antenna metadata (dish size, type, capabilities)
- [x] Modify display logic to always show all antennas
- [x] Merge API activity data onto static list
- [x] Indicate completely idle antennas (not in API response) differently
- [x] Consistent UI - antennas don't pop in/out

## Implementation Notes

**2026-02-05**: Implemented static antenna reference list.

### Files Changed
- Created `data/antennas.json` with station-grouped antenna metadata
- Updated `collect_rates.py`:
  - Added `load_antenna_data()` function
  - Added `dish_idle` symbol (○) and `star` symbol (★) to SYMBOLS
  - Added `format_idle_dish()` helper for completely idle antennas
  - Modified `display_dsn_data_horizontal()` to iterate static antenna list
  - Passed `antenna_data` through call chain

### Antenna States
- `▸` (dish_active) - Active with data signals
- `▹` (dish_inactive) - In API but no data signals
- `○` (dish_idle) - Not in API response (completely idle)

### Schema
```json
{
  "Goldstone": {
    "DSS14": { "name": "Mars Antenna", "size": 70, "type": "main" },
    "DSS24": { "size": 34, "type": "BWG" }
  }
}
```

## Related

- [[NOTE-0015]] - Original note (archived)
- [[TASK-0024]] - Main antenna indicator (implemented together)
