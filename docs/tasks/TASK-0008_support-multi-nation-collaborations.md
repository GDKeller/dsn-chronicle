---
id: TASK-0008
title: Support multi-nation collaboration flags
status: backlog
created: 2026-01-24
---

# TASK-0008: Support multi-nation collaboration flags

## Problem

Some spacecraft are joint missions between multiple countries/agencies (e.g., US-Japan, ESA-NASA collaborations). Currently only a single flag is shown based on the primary agency. We want to display multiple flags to make collaborations visible.

## Examples

- SOHO: ESA/NASA collaboration → 🇪🇺🇺🇸
- James Webb: NASA/ESA/CSA → 🇺🇸🇪🇺🇨🇦
- Cassini-Huygens: NASA/ESA/ASI → 🇺🇸🇪🇺🇮🇹

## Acceptance Criteria

- [ ] Spacecraft data supports multiple agencies/nations
- [ ] Multiple flags display for collaborative missions
- [ ] Display remains readable (consider max 2-3 flags)
- [ ] Column alignment handled appropriately (coordinate with TASK-0006)
- [ ] Fallback gracefully if collaboration data not available

## Implementation Considerations

1. **Data structure**: Add `collaborators` or `agencies` array field to spacecraft data
2. **Display logic**: Show primary flag + collaboration flags (maybe smaller or secondary)
3. **Width handling**: Multiple flags will affect column alignment more significantly
4. **Truncation**: If >3 agencies, show first 2-3 + indicator

## Files to Modify

- `collect_rates.py` - `get_spacecraft_flag()` function
- Spacecraft data JSON structure
