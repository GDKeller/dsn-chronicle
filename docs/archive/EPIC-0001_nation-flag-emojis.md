---
type: epic
status: done
created: 2026-01-24
completed: 2026-01-30
tags: [ui, emoji, spacecraft]
---

# EPIC-0001: Nation Flag Emojis for DSN Live View

Display flag emojis next to spacecraft names in the DSN live terminal view to indicate the operating nation/agency.

## Goal

Make it immediately visible which country/agency operates each spacecraft communicating with the Deep Space Network.

## Tasks

- [x] [[TASK-0005]] - Add nation flag emojis to DSN live view
- [x] [[TASK-0006]] - Fix column alignment when flag emojis are displayed
- [x] [[TASK-0007]] - Add placeholder flag for unmapped agencies
- [x] [[TASK-0008]] - Support multi-nation collaboration flags
- [x] [[TASK-0009]] - Investigate SWFO callsign mapping

## Completed Work

- Added `AGENCY_FLAGS` constant mapping 23 agencies to flag emojis (including NOAA)
- Added `AGENCY_TEXT_FLAGS` mapping for text-based country codes `[US]`, `[EU]`, etc.
- Added `load_spacecraft_data()` and `get_spacecraft_flag()` helper functions
- Updated display chain to pass spacecraft data through
- Added `--spacecraft-data` and `--text-flags` CLI arguments
- Added 🏳️ placeholder for unknown/unmapped spacecraft
- Added `visible_width()` and `pad_to_width()` for proper terminal width calculation
- Added SWFO (Space Weather Follow-On) to spacecraft data
- 19 tests for flag functionality and width calculation
- Horizontal mode automatically uses text flags (workaround for Terminal.app emoji bugs)

## Known Issues

- Flag emojis don't render in Tabby terminal (terminal limitation, not fixable)
- Flag emojis cause rendering bugs in Terminal.app horizontal mode (blank lines, misalignment)
  - Workaround: Horizontal mode auto-uses text flags `[US]` instead
  - See [[NOTE-0011]] - Revisit after implementing box drawing characters

## Branch

`feat/nation-flag-emojis`
