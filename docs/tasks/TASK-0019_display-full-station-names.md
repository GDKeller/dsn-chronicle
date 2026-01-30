---
type: task
status: backlog
priority: 3
created: 2026-01-30
tags: [display, ui]
---

# TASK-0019: Display full station names instead of shortnames

## Description

Currently station headers show abbreviated names (GDSCC, MDSCC, CDSCC). Should display full names for clarity.

## Current

```
         ◉ GDSCC          ┃         ◉ MDSCC          ┃         ◉ CDSCC
```

## Expected

```
       ◉ Goldstone        ┃         ◉ Madrid         ┃        ◉ Canberra
```

## Acceptance Criteria

- [ ] Display full station names in horizontal mode headers
- [ ] Consider adding `--short-names` flag to revert to abbreviated names if needed
- [ ] Ensure alignment still works with longer names
