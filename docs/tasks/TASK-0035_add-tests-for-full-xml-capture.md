---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0034]
---

# TASK-0035: Integration tests and regression verification for full XML capture

Each task in the EPIC includes its own unit tests (incremental testing). This
task covers **integration testing** across the full pipeline and final regression
verification.

## Test Fixture

Update `tests/fixtures/sample_dsn.xml` (or add a new `sample_dsn_full.xml`)
with a realistic XML snapshot containing all attribute types:

- Multiple stations with timeUTC and timeZoneOffset
- Dishes in various states: active tracking, stowed (`windSpeed=""`), maintenance
- All signal types: `data`, `carrier`, `none` (including non-zero dataRate with `signalType="none"`)
- Multiple signals per dish (different bands, different spacecraft)
- Duplicate identical signals (observed in real data)
- Targets with real ranges and sentinel values (`id="99"`, range=`"-1"`)

## Integration Tests

- **Full pipeline**: fetch bytes → `parse_xml_full()` → `insert_snapshot()` → query back → verify all fields
- **Dual insert path**: verify both `observations` and `archive_*` tables populated from same XML
- **Deduplication**: insert same snapshot twice → verify second is silently skipped
- **Raw XML round-trip**: insert with raw XML → decompress → verify matches original
- **Migration**: create DB with only `observations` → run init → verify `archive_*` tables added

## Regression

- All existing 54+ tests must pass without modification
- Existing parser functions return identical results
- Existing database functions work against both fresh and migrated DBs

## Acceptance Criteria

- [ ] Realistic full-attribute XML fixture created
- [ ] Integration tests for full parse → store → verify pipeline
- [ ] Deduplication behavior tested
- [ ] Raw XML compression round-trip tested
- [ ] Schema migration tested (old DB → new DB)
- [ ] All existing tests pass (zero regressions)
- [ ] `pytest` runs clean with no warnings related to new code
