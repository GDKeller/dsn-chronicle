---
type: task
status: done
priority: 3
created: 2026-02-06
completed: 2026-02-06
tags: [dsn, antennas, naming, data]
parent: "[[EPIC-0003]]"
blocked_by:
  - "[[TASK-0025]]"
---

# TASK-0026: Populate antenna friendly names in data file

## Description

Add friendly names to all antennas in `data/antennas.json` based on research from TASK-0025.

## Final State

The `name` field is now populated for both antennas with verified nicknames:
```json
"DSS14": { "name": "Mars Antenna", "size": 70, "type": "main" }
"DSS43": { "name": "Ballima", "size": 70, "type": "main" }
```

## Research Outcome

Per TASK-0025 research findings (expanded search):

**Two verified official nicknames** found among currently operational antennas:
1. **DSS14 "Mars Antenna"** - already present
2. **DSS43 "Ballima"** - Aboriginal name meaning "very far away", from official plaque at 1973 opening

Added DSS43 name to `data/antennas.json`.

## Acceptance Criteria

- [x] Add `name` field to all antennas that have known nicknames
  - DSS14 "Mars Antenna" - already present
  - DSS43 "Ballima" - added
- [x] Leave `name` field absent (not null) for antennas without nicknames
  - Current state is correct
- [x] Document source of each name in commit message or PR
  - DSS14: [NASA](https://www.nasa.gov/image-article/mars-antenna-big-antenna/)
  - DSS43: [Official Plaque](https://readtheplaque.com/plaque/deep-space-station-43-ballima), [Honeysuckle Creek](https://honeysucklecreek.net/other_stations/tidbinbilla/DSS-43_rationale.html)

## Related

- [[NOTE-0016]] - Original note
- [[TASK-0025]] - Research antenna nicknames (blocker) - completed
- [[TASK-0027]] - Add CLI flag for antenna format (blocked by this)
