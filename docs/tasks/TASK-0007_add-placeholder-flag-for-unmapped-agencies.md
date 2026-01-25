---
id: TASK-0007
title: Add placeholder flag for unmapped agencies
status: backlog
created: 2026-01-24
---

# TASK-0007: Add placeholder flag for unmapped agencies

## Problem

When a spacecraft has no agency mapping or is missing from the spacecraft data, no flag is displayed. This creates inconsistent visual output and contributes to column alignment issues (see TASK-0006).

## Solution

Use 🏳️ (white flag) as a placeholder for spacecraft without a mapped agency/nation. This emoji renders correctly in both Terminal.app and Tabby.

## Acceptance Criteria

- [ ] Spacecraft without agency data display 🏳️ instead of empty string
- [ ] Spacecraft with unmapped agencies display 🏳️
- [ ] Column alignment remains consistent (coordinate with TASK-0006)
- [ ] Add tests for placeholder behavior

## Implementation

Update `get_spacecraft_flag()` in `collect_rates.py`:

```python
def get_spacecraft_flag(spacecraft_id: str, spacecraft_data: dict[str, dict]) -> str:
    """Get flag emoji for a spacecraft based on its agency."""
    if spacecraft_id not in spacecraft_data:
        return "🏳️"  # Placeholder for unknown spacecraft
    agency = spacecraft_data[spacecraft_id].get("centerOrAgency", "")
    return AGENCY_FLAGS.get(agency, "🏳️")  # Placeholder for unmapped agency
```

## Dependencies

- Should coordinate with TASK-0006 (column alignment) to ensure consistent width handling
