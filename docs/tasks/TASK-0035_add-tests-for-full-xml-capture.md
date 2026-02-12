---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0035: Add tests for full XML capture pipeline

- Update `tests/fixtures/sample_dsn.xml` (or add a new fixture) with a
  realistic XML snapshot containing all attribute types
- Test the new full-fidelity parser against the fixture
- Test schema creation and migration on a fresh DB and an existing DB
- Test that full insert round-trips correctly (insert → query → verify)
- Verify existing tests still pass (no regressions)
