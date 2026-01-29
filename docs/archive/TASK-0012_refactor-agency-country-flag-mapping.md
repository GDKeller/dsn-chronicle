---
type: task
status: done
priority: 3
created: 2026-01-26
completed: 2026-01-29
tags: [flags, data-model, refactor]
---

# TASK-0012: Refactor agency-country-flag mapping to two-level structure

## Description

Current implementation maps agencies directly to flag emojis. Refactor to a more robust two-level mapping:

1. Agency → Country Code
2. Country Code → Flag/Display

## Current Implementation

```python
AGENCY_FLAGS = {
    "JPL": "...",
    "ESA": "...",
    ...
}
```

## Proposed Implementation

```python
AGENCY_COUNTRIES = {
    "JPL": "US",
    "GSFC": "US",
    "ESA": "EU",
    "JAXA": "JP",
    ...
}

COUNTRY_FLAGS = {
    "US": "...",
    "EU": "...",
    "JP": "...",
    ...
}
```

## Benefits

- Easier to maintain country data separately from agency data
- Could support multi-nation missions (agency maps to multiple countries)
- Single source of truth for country codes
- Enables future features like filtering by country
- Text flags `[US]` already use this pattern (AGENCY_TEXT_FLAGS)

## Acceptance Criteria

- [x] Create AGENCY_COUNTRIES mapping → `data/agencies.json`
- [x] Create COUNTRY_FLAGS mapping → `data/countries.json`
- [x] Refactor get_spacecraft_flag() to use two-level lookup
- [x] Maintain backward compatibility
- [ ] Update tests (deferred)

## Implementation Notes

Completed 2026-01-29. Data extracted to JSON files:
- `data/agencies.json` - agency → {name, country, type, parent}
- `data/countries.json` - country → {name, emoji, text}
- Added "unknown" entry for fallback display

See [[REFE-0005]] for full documentation.

## Related

- [[TASK-0008]] - Multi-nation collaboration flags (benefits from this refactor)
