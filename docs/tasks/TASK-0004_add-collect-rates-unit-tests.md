---
type: task
status: backlog
priority: 2
created: 2026-01-24
tags: [testing, python]
---
# Add unit tests for collect_rates core functions

## Description

The `collect_rates.py` script lacks unit tests. Core functions should have test coverage to catch regressions and validate behavior.

## Acceptance Criteria

### Unit Tests (High Priority)

- [ ] `SpacecraftRates.add_rate()` - test rate accumulation
- [ ] `SpacecraftRates.merge()` - test merging two rate objects
- [ ] `SpacecraftRates.to_dict()` / `from_dict()` - test serialization round-trip
- [ ] `format_rate()` - test boundary conditions and formatting
- [ ] `parse_xml_content()` - test valid XML, invalid XML, edge cases
- [ ] `parse_xml_timeseries()` - test timestamp extraction, observation structure

### Edge Cases to Test

- [ ] Empty XML content
- [ ] Malformed XML
- [ ] Missing required elements
- [ ] Invalid data rates (non-numeric, negative, zero)
- [ ] Network failures during collection
- [ ] Ctrl+C during database write

## Test File Structure

```
scripts/
├── tests/
│   ├── __init__.py
│   ├── test_models.py           # SpacecraftRates tests
│   ├── test_parser.py           # XML parsing tests
│   ├── test_database.py         # SQLite operation tests
│   ├── test_format.py           # format_rate() tests
│   ├── fixtures/
│   │   ├── sample_dsn.xml       # Valid XML sample
│   │   ├── malformed.xml        # Invalid XML for error testing
│   │   └── empty.xml            # Edge case
│   └── conftest.py              # pytest fixtures
```

## Source

Identified in code review: `docs/archive/COLLECT_RATES_REVIEW.md`
