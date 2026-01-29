---
type: note
status: processed
created: 2026-01-26
spawned:
  - "[[TASK-0016]]"
tags: [display, ui, ux, cli]
---

# Friendly Spacecraft Display Names

> **Note**: This NOTE spawned [[TASK-0016]] on 2026-01-26.

## Problem

Full spacecraft names can be very long and get truncated in the display:
- "James Webb Space Telescope" → "James Webb Space T..."
- "Lunar Reconnaissance Orbiter" → "Lunar Reconnaisanc..."
- "Advanced Composition Explorer" → "Advanced Compositi..."

## Proposal

Add a CLI flag (possibly default) to show shorter "friendly" names:
- JWST instead of "James Webb Space Telescope"
- LRO instead of "Lunar Reconnaissance Orbiter"
- ACE instead of "Advanced Composition Explorer"
- Voyager 1 instead of "Voyager 1" (already short)

## Implementation Options

1. **Use existing callsigns**: The DSN data includes callsigns (VGR1, JWST, etc.)
2. **Create friendly name mapping**: Manual mapping of ID → short name
3. **Abbreviation algorithm**: Auto-generate abbreviations (risky)

## CLI Interface

```bash
# Possible flags
python collect_rates.py live --short-names    # Use abbreviations
python collect_rates.py live --full-names     # Use full names (if short is default)
python collect_rates.py live -s               # Short flag for --short-names
```

## Considerations

- Should this be the default? Full names are more descriptive for newcomers
- Config file could set user preference ([[NOTE-0008]])
- Callsigns may not be human-friendly (e.g., "VGR1" vs "Voyager 1")

## Related

- [[NOTE-0006]] - Callsign display flag
- [[NOTE-0008]] - CLI config file
