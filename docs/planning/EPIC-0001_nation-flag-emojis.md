---
type: epic
status: current
created: 2026-01-24
tags: [ui, emoji, spacecraft]
---

# EPIC-0001: Nation Flag Emojis for DSN Live View

Display flag emojis next to spacecraft names in the DSN live terminal view to indicate the operating nation/agency.

## Goal

Make it immediately visible which country/agency operates each spacecraft communicating with the Deep Space Network.

## Tasks

- [x] [[TASK-0005]] - Add nation flag emojis to DSN live view *(done)*
- [ ] [[TASK-0006]] - Fix column alignment when flag emojis are displayed
- [ ] [[TASK-0007]] - Add placeholder flag for unmapped agencies
- [ ] [[TASK-0008]] - Support multi-nation collaboration flags
- [ ] [[TASK-0009]] - Investigate SWFO callsign mapping

## Completed Work

- Added `AGENCY_FLAGS` constant mapping 22 agencies to flag emojis
- Added `load_spacecraft_data()` and `get_spacecraft_flag()` helper functions
- Updated display chain to pass spacecraft data through
- Added `--spacecraft-data` CLI argument
- 9 tests for flag functionality

## Known Issues

- Column alignment breaks in Terminal.app due to emoji width (TASK-0006)
- Flag emojis don't render in Tabby terminal (terminal limitation, not fixable)
- Some spacecraft missing agency data show no flag (TASK-0007, TASK-0009)

## Branch

`feat/nation-flag-emojis`
