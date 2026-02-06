---
type: task
status: wont-do
priority: 4
created: 2026-02-06
closed: 2026-02-06
tags: [dsn, antennas, naming, cli]
parent: "[[EPIC-0003]]"
---

# TASK-0027: Add CLI flag for antenna display format

## Status: Won't Do

**Reason:** After thorough research (TASK-0025), only 2 of 15 operational antennas have verified names:
- DSS14 "Mars Antenna" (Goldstone)
- DSS43 "Ballima" (Canberra)

Adding a CLI flag that affects only 13% of antennas is not worth the implementation effort. The DSS identifier format is universally recognized and used by operators and enthusiasts.

## Original Description

Add a CLI flag to toggle between antenna identifier formats in the display.

## Proposed Interface (Not Implemented)

```
--antenna-format=dss    (default) Display as "DSS14", "DSS43", etc.
--antenna-format=name   Display friendly name if available, fallback to DSS format
```

## Related

- [[NOTE-0016]] - Original note
- [[TASK-0025]] - Research antenna nicknames (complete)
- [[TASK-0026]] - Populate antenna names (complete)
- [[REFE-0007]] - Research findings
