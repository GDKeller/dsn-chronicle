---
type: task
status: done
priority: 3
created: 2026-01-30
completed: 2026-02-01
tags: [display, ui]
---

# TASK-0019: Display full station names instead of shortnames

## Description

Currently station headers show abbreviated names (GDSCC, MDSCC, CDSCC). Should display full names for clarity.

## Current

```
         ◉ GDSCC          ┃         ◉ MDSCC          ┃         ◉ CDSCC
```

## Expected

```
       ◉ Goldstone        ┃         ◉ Madrid         ┃        ◉ Canberra
```

## Acceptance Criteria

- [x] Display full station names in horizontal mode headers
- [x] Consider adding `--short-names` flag to revert to abbreviated names if needed
- [x] Ensure alignment still works with longer names

## Implementation Notes

**2026-02-01**: Implemented full station names as default.

- Full names (Goldstone, Madrid, Canberra) now display by default
- Added `--short-names` CLI flag to use abbreviated names (GDSCC, MDSCC, CDSCC)
- Updated function signatures: `display_dsn_data_horizontal`, `display_dsn_data`, `collect_live`
- Alignment handled by existing `col_widths` distribution logic
