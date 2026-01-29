---
type: task
status: backlog
priority: 3
created: 2026-01-26
tags: [cli, display, feature]
---

# TASK-0013: Add CLI flag for callsign display options

## Description

Add a CLI flag to toggle display of spacecraft callsigns alongside or instead of friendly names.

## Proposed Options

```bash
--callsign=none     # Default, friendly name only
--callsign=prefix   # "JWST - James Webb..."
--callsign=suffix   # "James Webb... (JWST)"
--callsign=only     # Just the callsign
```

Or simpler:
```bash
--show-callsigns    # Show: "JWST - James Webb Space Telescope"
--callsigns-only    # Show: "JWST"
```

## Use Cases

- Quick identification for users familiar with callsigns
- Matching output to NASA DSN Now display
- Compact display mode for narrow terminals

## Acceptance Criteria

- [ ] Add CLI flag(s) for callsign display mode
- [ ] Implement display logic for each mode
- [ ] Update help text
- [ ] Consider interaction with --short-names flag (TASK-0016)

## Related

- [[TASK-0016]] - Friendly spacecraft names (overlapping concern)
- [[NOTE-0008]] - CLI config file (could store preference)
