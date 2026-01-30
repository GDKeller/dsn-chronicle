---
type: task
status: backlog
priority: 2
created: 2026-01-30
tags: [display, ui, feature]
---

# TASK-0020: Add compact display mode

## Description

Add a `--compact` flag that creates a denser display by:
- Putting spacecraft on the same line as the antenna
- Eliminating extra whitespace between entries
- Showing only callsigns (not full names)
- Condensing rate display

## Current (Normal Mode)

```
▸ DSS25
  [US] Voyager 1
    ▼ 720.00 kb/s

▸ DSS26
  · · ·
```

## Expected (Compact Mode)

```
▸ DSS25  [US] VGR1  ▼720kb/s
▹ DSS26  —
```

## Acceptance Criteria

- [ ] Add `--compact` / `-C` flag to live subcommand
- [ ] Spacecraft name on same line as dish
- [ ] Use callsigns instead of full names
- [ ] Condense rate format (720kb/s instead of 720.00 kb/s)
- [ ] Minimal/no blank lines between dishes
- [ ] Use dash or similar for inactive dishes instead of "· · ·"
