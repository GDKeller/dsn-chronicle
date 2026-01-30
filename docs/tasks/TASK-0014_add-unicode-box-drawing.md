---
type: task
status: done
priority: 2
created: 2026-01-26
tags: [display, ui, polish]
---

# TASK-0014: Add Unicode box drawing characters for table display

## Description

Use proper Unicode box drawing characters for cleaner table/grid display instead of ASCII characters.

## Current

```
| . GDSCC              | . MDSCC              | . CDSCC
------------------------------------------------------------
```

## Proposed

```
 . GDSCC               . MDSCC               . CDSCC
----------------------------------------------------------------------------
```

Or with proper box drawing:

```
 . GDSCC               . MDSCC               . CDSCC
----------------------------------------------------------------------------
```

## Box Drawing Characters Reference

```
-- -- -- -- -- -- -- -- -- -- --   Light
-- -- -- -- -- -- -- -- -- -- --   Heavy
-- -- -- -- -- -- -- -- -- -- --   Double
```

## Acceptance Criteria

- [x] Replace ASCII table characters with Unicode box drawing
- [ ] Test across multiple terminals (Terminal.app, iTerm2, VS Code)
- [x] Add `--ascii` flag for pure ASCII fallback mode
- [ ] Ensure proper alignment with new characters

## Considerations

- Most modern terminals support Unicode box drawing
- May need fallback for limited terminals
- After implementing, revisit flag emoji display ([[NOTE-0011]])

## Implementation Notes

**2026-01-30**: Implemented Unicode box drawing characters in `collect_rates.py`:
- Added `BOX_CHARS` config dict with unicode/ascii variants
- Using consistent HEAVY-weight characters for visual clarity:
  - `━` (U+2501) - heavy horizontal lines
  - `┃` (U+2503) - heavy vertical column separators
  - `┳` (U+2533) - T-junction for top border
  - `╋` (U+254B) - cross for header/data separator
- Connected table borders with proper intersections
- Added `--ascii` flag to live subparser for fallback mode (uses `-`, `|`, `+`)
- Dim color styling on all border elements for visual hierarchy
- Added tests in `tests/test_flags.py::TestBoxDrawingChars`

## Related

- [[NOTE-0011]] - Revisit flag emojis after box drawing implementation
