---
type: epic
status: done
created: 2026-02-06
completed: 2026-02-06
tags: [dsn, antennas, data, display]
---

# EPIC-0003: Antenna Data & Display Enhancements

Improve antenna data management and display with static reference data, visual indicators for main antennas, and support for friendly names.

## Goal

Transform antenna display from purely dynamic (only shows what API returns) to a complete, consistent view of all DSN antennas with rich metadata and visual differentiation.

## Tasks

- [x] [[TASK-0023]] - Add static antenna reference data file
- [x] [[TASK-0024]] - Add main antenna visual indicator
- [x] [[TASK-0025]] - Research DSN antenna nicknames
- [x] [[TASK-0026]] - Populate antenna friendly names in data file
- [~] [[TASK-0027]] - Add CLI flag for antenna display format (won't do - only 2/15 antennas have names)

## Completed Work

- Created `data/antennas.json` with station-grouped antenna reference data
- Schema supports size, type, and optional friendly name fields
- Three-state visual indicators for antennas:
  - Regular (34m): ● active, ○ inactive, ◌ idle
  - Main (70m): ★ active, ☆ inactive, ◇ idle
- Main antennas always sorted first within each station
- Canonical station ordering: Goldstone, Madrid, Canberra
- Idle antennas (not in API) now visible with distinct styling
- Researched official antenna nicknames from NASA and historical sources
- Found two verified official nicknames:
  - DSS14 "Mars Antenna" (already populated)
  - DSS43 "Ballima" (Aboriginal, added)
- Created [[REFE-0007]] documenting all antenna names research

## Notes

- [[NOTE-0016]] - Original idea for antenna friendly names
- [[REFE-0007]] - Full antenna names reference document
- DSS63 "Nieve" mentioned in some sources but not verified
