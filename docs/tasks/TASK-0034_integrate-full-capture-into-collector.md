---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0034: Integrate full XML capture into the live collector

Update `collector/live.py` to use the new full-fidelity parser (TASK-0032)
and storage functions (TASK-0033) during the polling loop. Each fetched XML
snapshot should be stored in its entirety in the expanded schema.

The existing timeseries observation insert path should remain active so that
the current `observations` table continues to be populated for backward
compatibility with exports and the TUI.
