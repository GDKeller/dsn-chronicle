---
type: task
status: done
created: 2026-01-24
completed: 2026-01-29
tags: [ui, emoji, data]
---

# TASK-0008: Support multi-nation collaboration flags

## Problem

Some spacecraft are joint missions between multiple countries/agencies (e.g., US-Japan, ESA-NASA collaborations). Currently only a single flag is shown based on the primary agency. We want to display multiple flags to make collaborations visible.

## Examples

- SOHO: ESA/NASA collaboration → 🇪🇺🇺🇸
- James Webb: NASA/ESA/CSA → 🇺🇸🇪🇺🇨🇦
- Cassini-Huygens: NASA/ESA/ASI → 🇺🇸🇪🇺🇮🇹

## Acceptance Criteria

- [x] Spacecraft data supports multiple agencies/nations
- [x] Multiple flags display for collaborative missions
- [x] Display remains readable (max 3 flags, configurable)
- [x] Column alignment handled appropriately
- [x] Fallback gracefully if collaboration data not available

## Implementation Notes

**2026-01-29**: Completed.

Data structure (from [[TASK-0012]]):
- `agencies` field is an array in spacecraft.json
- Examples: SOLAR `["GSFC", "NOAA"]`, GTL `["GSFC", "JAXA"]`

Display logic in `get_spacecraft_flag()`:
- Collects unique country codes from all agencies (deduplicates)
- SOLAR (GSFC+NOAA, both US) → 🇺🇸 (single flag)
- GTL (GSFC+JAXA, US+JP) → 🇺🇸🇯🇵 (multi-flag)
- LICI (APL+ASI, US+IT) → 🇺🇸🇮🇹 (multi-flag)
- Text mode: `[US][JP]`
- Max flags configurable (default 3)

## Implementation Considerations

1. **Data structure**: Add `collaborators` or `agencies` array field to spacecraft data
2. **Display logic**: Show primary flag + collaboration flags (maybe smaller or secondary)
3. **Width handling**: Multiple flags will affect column alignment more significantly
4. **Truncation**: If >3 agencies, show first 2-3 + indicator

## Files to Modify

- `collect_rates.py` - `get_spacecraft_flag()` function
- Spacecraft data JSON structure
