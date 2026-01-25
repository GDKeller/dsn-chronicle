---
id: TASK-0009
title: Investigate SWFO callsign mapping
status: backlog
created: 2026-01-24
---

# TASK-0009: Investigate SWFO callsign mapping

## Problem

The SWFO spacecraft callsign appears in DSN live view but has no flag displayed, indicating it's either:
1. Missing from the spacecraft data entirely
2. Present but missing agency/nation information
3. Has an agency that isn't mapped in AGENCY_FLAGS

## Tasks

- [ ] Identify what SWFO is (Space Weather Follow-On?)
- [ ] Check if SWFO exists in spacecraft data
- [ ] Determine the operating agency
- [ ] Add proper mapping if missing
- [ ] Verify flag displays correctly after fix

## Research

SWFO likely refers to the Space Weather Follow-On mission. Need to confirm:
- Full mission name
- Operating agency (likely NASA/NOAA)
- Launch date and status
- Correct callsign format

## Files to Check

- Spacecraft data JSON file
- `AGENCY_FLAGS` constant in `collect_rates.py`
