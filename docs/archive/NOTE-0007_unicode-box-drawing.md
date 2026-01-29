---
type: note
status: processed
created: 2026-01-26
spawned:
  - "[[TASK-0014]]"
tags: [display, ui, polish]
---

# Unicode Box Drawing Characters

> **Note**: This NOTE spawned [[TASK-0014]] on 2026-01-26.

## Idea

Use proper Unicode box drawing characters for cleaner table/grid display.

## Current

```
| . GDSCC              | . MDSCC              | . CDSCC
------------------------------------------------------------
```

## Proposed

```
 . GDSCC               . MDSCC               . CDSCC
------------------------------------------------------------
```

## Box Drawing Characters Reference

```
-- -- -- -- -- -- -- -- -- -- --   Light
-- -- -- -- -- -- -- -- -- -- --   Heavy
-- -- -- -- -- -- -- -- -- -- --   Double
```

## Considerations

- Terminal font support (most modern terminals support these)
- May need fallback for limited terminals
- Could add `--ascii` flag for pure ASCII mode
