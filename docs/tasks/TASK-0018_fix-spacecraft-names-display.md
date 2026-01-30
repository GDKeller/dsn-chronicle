---
type: task
status: done
priority: 1
created: 2026-01-30
completed: 2026-01-30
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

- [x] Display friendly names from spacecraft.json instead of callsigns
- [x] Fall back to callsign if no friendly name available
- [x] Verify names display correctly in both horizontal and vertical modes

## Solution

Updated `displayName` fields in `data/spacecraft.json` with friendly short names derived from fullName. Examples:

| Callsign | Before | After |
|----------|--------|-------|
| VGR1 | Voyager 1 | Voyager 1 |
| MRO | MRO | Mars Recon Orbiter |
| JWST | JWST | Webb |
| NHPC | NHPC | New Horizons |
| EURC | EURC | Europa Clipper |
| THB | THB | ARTEMIS B |
| SPP | SPP | Parker Probe |

The code logic in `load_spacecraft_names()` was already correct - it uses `displayName` from spacecraft.json. The data simply needed better values.
