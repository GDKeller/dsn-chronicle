---
type: task
status: backlog
priority: 3
created: 2026-01-24
tags: [cleanup, python]
---
# Remove dead code from collect_rates.py

## Description

The code review identified unused code that should be removed:

1. **Unused function:** `process_archive()` (lines 885-912) is defined but never called. The `cmd_archive()` function (line 1270) performs its own processing loop.

2. **Unused parameter:** `spacecraft_names` parameter in `cmd_archive()` (line 1270) is never used inside the function.

## Acceptance Criteria

- [ ] Remove the `process_archive()` function
- [ ] Remove the `spacecraft_names` parameter from `cmd_archive()`
- [ ] Update any callers of `cmd_archive()` to not pass the parameter
- [ ] Verify the archive command still works correctly

## Source

Identified in code review: `docs/archive/COLLECT_RATES_REVIEW.md`
