---
type: task
status: done
created: 2026-01-25
tags: [data, spacecraft, display]
---

# TASK-0010: Fix missing friendly names for M01O, MRO, SOHO

## Problem

The following spacecraft callsigns are displaying without friendly names in the DSN live view:
- `M01O`
- `MRO`
- `SOHO`

## Tasks

- [x] Check if these callsigns exist in spacecraftNames.json
- [x] Check if they exist in spacecraft.json
- [x] Identify the correct friendly names
- [x] Add missing mappings
- [x] Verify names display correctly

## Resolution

The root cause was that `data/spacecraftNames.json` did not exist. The display code uses this file for callsign → friendly name lookups, falling back to the callsign itself when not found.

Generated `spacecraftNames.json` from `spacecraft.json` with 104 name mappings.

## Expected Names

- **M01O**: Mars Odyssey (2001 Mars Odyssey)
- **MRO**: Mars Reconnaissance Orbiter
- **SOHO**: Solar and Heliospheric Observatory (ESA/NASA)

## Files to Check

- `data/spacecraftNames.json` - **DOES NOT EXIST** (likely the root cause)
- `data/spacecraft.json` - Has correct friendlyName entries for all three

## Initial Finding

The callsigns ARE in `spacecraft.json` with correct friendly names:
- M01O: "Mars '01 Odyssey"
- MRO: "Mars Reconnaissance Orbiter (MRO)"
- SOHO: "Solar and Heliospheric Observatory (SOHO)"

But `spacecraftNames.json` doesn't exist. The display code may be:
1. Looking for names in wrong file
2. Not falling back to spacecraft.json correctly
3. Using a different code path that bypasses spacecraft data
