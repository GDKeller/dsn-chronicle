---
type: task
status: backlog
priority: 3
created: 2026-01-26
tags: [spacecraft, naming, monitoring]
---

# TASK-0011: Monitor DSN for SWFO/SOLAR-1 callsign changes

## Description

SWFO-L1 will be renamed to SOLAR-1 once it reaches its intended orbit around the Sun-Earth L1 point. Expected arrival: January 2026, operational transition mid-2026.

Monitor the DSN feed to detect when/if the callsign changes from `SWFO` to `SOLAR1` or similar.

## Acceptance Criteria

- [ ] Check DSN Mission Contact List 2026 PDF for SWFO/SOLAR-1 info
- [ ] Monitor live DSN feed after January 2026 for callsign changes
- [ ] If callsign changes, update spacecraft.json mapping
- [ ] Consider adding alias support for spacecraft with multiple names

## Source

NOAA mission info: https://www.nesdis.noaa.gov/our-satellites/future-programs/swfo/space-weather-follow-lagrange-1-swfo-l1

## Related

- [[TASK-0009]] - Original SWFO investigation (archived)
- [[RESO-0001]] - DSN Mission Contact List 2026
