---
type: note
status: processed
created: 2026-01-26
spawned:
  - "[[TASK-0013]]"
tags: [cli, display, feature]
---

# CLI Flag for Callsign Display

> **Note**: This NOTE spawned [[TASK-0013]] on 2026-01-26.

## Idea

Add a CLI flag to toggle display of spacecraft callsigns alongside friendly names.

## Current Behavior

Shows friendly name only:
```
... James Webb Space Telescope (JWST)
```

## Proposed Options

```bash
--show-callsigns    # Show: "... JWST - James Webb Space Telescope"
--callsigns-only    # Show: "... JWST"
```

Or a single flag with modes:
```bash
--callsign=none     # Default, friendly name only
--callsign=prefix   # "JWST - James Webb..."
--callsign=suffix   # "James Webb... (JWST)"
--callsign=only     # Just the callsign
```

## Use Cases

- Quick identification for users familiar with callsigns
- Matching output to NASA DSN Now display
- Compact display mode for narrow terminals
