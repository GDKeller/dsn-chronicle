---
type: task
status: backlog
priority: 1
created: 2026-01-30
tags: [display, ui, bug]
---

# TASK-0018: Fix spacecraft names not displaying

## Description

Currently only callsigns are displayed (e.g., "VGR1", "MRO") instead of friendly names (e.g., "Voyager 1", "Mars Reconnaissance Orbiter"). The spacecraft.json file contains displayName/fullName fields that should be used.

## Current

```
▸ DSS25
  [US] VGR1
    ▼ 720.00 kb/s
```

## Expected

```
▸ DSS25
  [US] Voyager 1
    ▼ 720.00 kb/s
```

## Acceptance Criteria

- [ ] Display friendly names from spacecraft.json instead of callsigns
- [ ] Fall back to callsign if no friendly name available
- [ ] Verify names display correctly in both horizontal and vertical modes
