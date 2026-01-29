---
type: task
status: backlog
priority: 2
created: 2026-01-26
tags: [display, ui, ux, cli]
---

# TASK-0016: Add CLI flag for friendly/short spacecraft names

## Description

Full spacecraft names can be very long and get truncated in the display. Add a CLI flag to show shorter "friendly" names.

## Problem

```
"James Webb Space Telescope" → "James Webb Space T..."
"Lunar Reconnaissance Orbiter" → "Lunar Reconnaisanc..."
"Advanced Composition Explorer" → "Advanced Compositi..."
```

## Proposed Solution

Show shorter names when flag is enabled:
- JWST instead of "James Webb Space Telescope"
- LRO instead of "Lunar Reconnaissance Orbiter"
- ACE instead of "Advanced Composition Explorer"
- Voyager 1 instead of "Voyager 1" (already short)

## CLI Interface

```bash
python collect_rates.py live --short-names    # Use abbreviations
python collect_rates.py live --full-names     # Use full names (if short is default)
python collect_rates.py live -s               # Short flag for --short-names
```

## Implementation Options

1. **Use existing callsigns**: DSN data includes callsigns (VGR1, JWST, etc.)
2. **Create friendly name mapping**: Manual mapping of ID → short name
3. **Abbreviation algorithm**: Auto-generate abbreviations (risky)

Recommendation: Option 2 - curated short names that are human-readable.

## Acceptance Criteria

- [ ] Add --short-names / --full-names CLI flags
- [ ] Create SHORT_NAMES mapping for common spacecraft
- [ ] Fallback to full name if no short name defined
- [ ] Consider making short names the default

## Considerations

- Should this be the default? Full names are more descriptive for newcomers
- Config file could set user preference ([[TASK-0015]])
- Callsigns may not be human-friendly (e.g., "VGR1" vs "Voyager 1")

## Related

- [[TASK-0013]] - Callsign display flag (overlapping concern)
- [[TASK-0015]] - CLI config file (could store preference)
