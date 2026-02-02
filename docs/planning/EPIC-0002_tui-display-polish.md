---
type: epic
status: current
created: 2026-01-30
tags: [ui, display, tui, polish]
---

# EPIC-0002: TUI Display Polish

Improve the terminal UI to be more polished, readable, and professional-looking.

## Goal

Transform the DSN live view from a basic text output into a polished TUI (Terminal User Interface) with proper visual hierarchy, Unicode box drawing, and flexible display options.

## Tasks

- [x] [[TASK-0014]] - Add Unicode box drawing characters for table display
- [x] [[TASK-0018]] - Fix spacecraft names not displaying (only callsigns show)
- [x] [[TASK-0019]] - Display full station names instead of shortnames
- [ ] [[TASK-0020]] - Add compact display mode
- [ ] [[TASK-0013]] - Add CLI flag for callsign display options
- [ ] [[TASK-0016]] - Add CLI flag for friendly/short spacecraft names

## Completed Work

- Light Unicode box drawing characters (─│┼┬┌┐└┘├┤┴) for clean visual appearance
- Fully enclosed box with corners and proper T-junctions at all intersections
- Vertical edge lines on left/right borders with padded content alignment
- New symbol set: ▸/▹ (dish active/inactive), ▼/▲ (data direction), • (bullet), · (idle)
- TUI-style header: title left, stats center, timestamp right
- Local time display (12-hour AM/PM) with --utc flag for UTC
- Dim styling for table borders and status line
- Progress indicator showing X/Y spacecraft seen
- Column width distribution for pixel-perfect terminal fill
- Full station names with country (Goldstone, USA / Madrid, Spain / Canberra, Australia)
- `--short-names` flag for abbreviated station names (GDSCC, MDSCC, CDSCC)
