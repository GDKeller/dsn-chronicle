---
type: note
status: processed
created: 2026-02-01
tags: [dsn, antennas, data-source, display]
spawned:
  - "[[TASK-0023]]"
---

# Static Antenna Reference List

## Problem

The DSN API XML does not return information for antennas that are completely idle. It only includes antennas that are:
- Actively communicating with spacecraft
- Active but not currently sending/receiving signals

This causes our display to show an incomplete picture of the physical array — antennas may appear and disappear based on activity state.

## Solution

Create a static reference list of all DSN antennas. The physical dishes don't change, so we should always display all of them regardless of what the API returns.

This provides:
- Accurate representation of the current state of each complex
- Consistent UI (antennas don't pop in/out)
- Clear indication of which antennas are truly idle vs. active

## Implementation

- Maintain a reference data file with all known DSN antennas
- Always render all antennas in the display
- Merge API data onto the static list (API data shows activity state)
- Antennas not in API response = completely idle
