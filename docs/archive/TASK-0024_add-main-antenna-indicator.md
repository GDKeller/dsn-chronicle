---
type: task
status: done
priority: 3
created: 2026-02-05
tags: [dsn, antennas, display, ui]
---

# TASK-0024: Add visual indicator for main antenna at each complex

## Description

Differentiate the main (70m) antenna at each DSN complex with a visual indicator, matching the official DSN Now visualizer behavior.

### Main Antennas

| Complex | Antenna | Size |
|---------|---------|------|
| Goldstone (GDSCC) | DSS14 | 70m |
| Canberra (CDSCC) | DSS43 | 70m |
| Madrid (MDSCC) | DSS63 | 70m |

## Acceptance Criteria

- [x] Identify main antenna at each complex in display
- [x] Add visual differentiation (icon, color, marker, or styling)
- [x] Indicator is clear but not distracting
- [x] Works in both horizontal and vertical display modes

## Implementation Notes

**2026-02-05**: Implemented main antenna indicator.

### Approach
Main antennas use **diamond symbols** (◆/◇) as prefix instead of triangles (▸/▹).

| Antenna Type | Active | Inactive | Idle |
|--------------|--------|----------|------|
| Main (70m) | ◆ | ◇ | ◇ |
| Regular (34m) | ▸ | ▹ | ○ |

Example: `◆ DSS43` (active main) vs `▸ DSS34` (active regular)

### Files Changed
- `data/antennas.json`: Added `"type": "main"` for 70m dishes
- `collect_rates.py`:
  - Added `main_active`, `main_inactive`, `main_idle` diamond symbols
  - Added `get_sorted_antenna_ids()` to sort main antennas first
  - Modified `format_dish_block()` to use diamond for main antennas
  - Modified `format_idle_dish()` to use diamond for idle main antennas
  - Modified vertical mode display to use diamond indicator

### Antenna Type Values
- `"main"` - 70m primary antenna (DSS14, DSS43, DSS63)
- `"BWG"` - 34m beam waveguide antenna
- `"HEF"` - 34m high efficiency antenna

### Sorting
Main antennas always appear first in each station column, followed by other antennas sorted by ID.

## Related

- [[NOTE-0017]] - Original note (archived)
- [[TASK-0023]] - Static antenna reference (implemented together)
