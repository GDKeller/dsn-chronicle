---
type: note
status: processed
created: 2026-02-01
tags: [dsn, antennas, naming, cli]
spawned:
  - "[[TASK-0025]]"
  - "[[TASK-0026]]"
  - "[[TASK-0027]]"
---

# Antenna Identifier Names

## Observation

DSN antennas may have identifier names beyond the standard "DSS XX" format (e.g., DSS 14, DSS 43, DSS 63).

## Potential Enhancement

- Research alternative/friendly names for antennas
- Consider adding a CLI flag to toggle between identifier formats:
  - `--antenna-format=dss` (default): "DSS 14"
  - `--antenna-format=name`: Use friendly/alternative names if available

## Research Needed

- What are the alternative names used?
- Are they official NASA designations or informal names?
- Which format do operators/enthusiasts prefer?
