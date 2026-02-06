---
type: note
status: processed
created: 2026-01-26
tags: [display, ui, flags, emoji, horizontal]
spawned:
  - "[[TASK-0022]]"
---

# Revisit Flag Emojis in Horizontal Mode

## Context

Flag emojis were disabled in horizontal mode due to Terminal.app rendering bugs that caused:
- Blank lines appearing between spacecraft names and signals
- Column separator `|` misalignment

Text flags `[US]` are used as a workaround.

## Revisit After

After implementing proper Unicode box drawing characters ([[TASK-0014]]), revisit flag emoji support in horizontal mode. The box drawing implementation may:

- Change how columns are calculated/rendered
- Provide more predictable character widths
- Allow for different padding strategies

## Testing Approach

1. Implement Unicode box drawing first
2. Test flag emojis with new rendering
3. Try different width calculations (1 vs 2)
4. Test across multiple terminals (Terminal.app, iTerm2, VS Code)

## Related

- [[TASK-0014]] - Unicode box drawing characters
- [[TASK-0006]] - Column alignment (archived)

