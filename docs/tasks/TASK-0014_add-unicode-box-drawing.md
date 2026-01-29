---
type: task
status: backlog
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

- [ ] Replace ASCII table characters with Unicode box drawing
- [ ] Test across multiple terminals (Terminal.app, iTerm2, VS Code)
- [ ] Add `--ascii` flag for pure ASCII fallback mode
- [ ] Ensure proper alignment with new characters

## Considerations

- Most modern terminals support Unicode box drawing
- May need fallback for limited terminals
- After implementing, revisit flag emoji display ([[NOTE-0011]])

## Related

- [[NOTE-0011]] - Revisit flag emojis after box drawing implementation
