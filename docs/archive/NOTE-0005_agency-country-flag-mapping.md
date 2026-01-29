---
type: note
status: processed
created: 2026-01-26
spawned:
  - "[[TASK-0012]]"
tags: [flags, data-model, refactor]
---

# Agency → Country → Flag Mapping

> **Note**: This NOTE spawned [[TASK-0012]] on 2026-01-26.

## Observation

Current implementation maps agencies directly to flag emojis:

```python
AGENCY_FLAGS = {
    "JPL": "...",
    "ESA": "...",
    "JAXA": "...",
    ...
}
```

## Proposed Improvement

More robust two-level mapping:

1. **Agency → Country Code**
   ```python
   AGENCY_COUNTRIES = {
       "JPL": "US",
       "GSFC": "US",
       "ESA": "EU",
       "JAXA": "JP",
       ...
   }
   ```

2. **Country Code → Flag/Display**
   ```python
   COUNTRY_FLAGS = {
       "US": "...",
       "EU": "...",
       "JP": "...",
       ...
   }
   COUNTRY_TEXT = {
       "US": "[US]",
       "EU": "[EU]",
       "JP": "[JP]",
       ...
   }
   ```

## Benefits

- Easier to maintain country data separately from agency data
- Could support multi-nation missions (agency maps to multiple countries)
- Single source of truth for country codes
- Enables future features like filtering by country
