---
type: task
status: backlog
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

- [ ] Check if these callsigns exist in spacecraftNames.json
- [ ] Check if they exist in spacecraft.json
- [ ] Identify the correct friendly names
- [ ] Add missing mappings
- [ ] Verify names display correctly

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
