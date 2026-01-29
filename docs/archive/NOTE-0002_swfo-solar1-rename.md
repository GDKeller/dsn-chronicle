---
type: note
status: processed
created: 2026-01-25
spawned:
  - "[[TASK-0011]]"
tags: [spacecraft, naming, swfo, noaa]
---

# SWFO-L1 Renaming to SOLAR-1

> **Note**: This NOTE spawned [[TASK-0011]] on 2026-01-26.

## Question

According to NOAA mission info (https://www.nesdis.noaa.gov/our-satellites/future-programs/swfo/space-weather-follow-lagrange-1-swfo-l1):

> "SWFO-L1 will be renamed Space weather Observations at L1 to Advance Readiness (SOLAR)-1, once it reaches its intended orbit around the Sun-Earth Lagrange 1 point."

Expected arrival at L1: January 2026, with operational transition mid-2026.

## Questions to Investigate

1. Does our spacecraft name mapping account for this rename?
   - Currently we have `SWFO` in spacecraft.json
   - Will DSN start using `SOLAR1` or similar callsign after rename?
   - Do we need both mappings?

2. Is this renaming info in our scraped mission resources?
   - Check RESO-0001 (DSN Mission Contact List 2026-January)
   - Check RESO-0002 (DSN Mission Set 2020)
   - The 2020 document predates SWFO-L1 launch
   - The 2026 document may have updated info

3. How does DSN handle spacecraft renames historically?
   - Do they change the callsign or keep the original?
   - Are both names used during transition period?

## Action Items

- [ ] Check DSN Mission Contact List 2026 PDF for SWFO/SOLAR-1 info
- [ ] Monitor live DSN feed after January 2026 for callsign changes
- [ ] Consider adding alias support for spacecraft with multiple names

## Related

- [[TASK-0009]] - Original SWFO investigation (done)
- [[RESO-0001]] - DSN Mission Contact List 2026
