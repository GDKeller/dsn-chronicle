---
type: task
status: done
created: 2026-01-24
tags: [data, spacecraft]
---

# TASK-0009: Investigate SWFO callsign mapping

## Problem

The SWFO spacecraft callsign appears in DSN live view but has no flag displayed, indicating it's either:
1. Missing from the spacecraft data entirely
2. Present but missing agency/nation information
3. Has an agency that isn't mapped in AGENCY_FLAGS

## Tasks

- [x] Identify what SWFO is (Space Weather Follow-On?)
- [x] Check if SWFO exists in spacecraft data
- [x] Determine the operating agency
- [x] Add proper mapping if missing
- [x] Verify flag displays correctly after fix

## Findings

**SWFO-L1 (Space Weather Follow On-Lagrange 1)** is a NOAA spacecraft launched September 24, 2025 aboard SpaceX Falcon 9. It monitors solar storms at the Sun-Earth L1 Lagrange point.

- **Agency**: NOAA (National Oceanic and Atmospheric Administration)
- **Status**: En route to L1, expected arrival January 2026
- **Rideshare partners**: NASA IMAP, Carruthers Geocorona Observatory

## Resolution

1. Added SWFO entry to `data/spacecraft.json` with `centerOrAgency: "NOAA"`
2. Added NOAA to `AGENCY_FLAGS` mapping in `collect_rates.py` (🇺🇸)
3. Added test for NOAA agency flag
