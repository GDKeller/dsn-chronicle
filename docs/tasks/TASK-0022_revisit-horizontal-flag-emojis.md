---
type: task
status: backlog
priority: 3
created: 2026-02-05
tags: [display, ui, flags, emoji]
---

# TASK-0022: Revisit flag emojis in horizontal display mode

## Description

Re-evaluate flag emoji support in horizontal display mode now that Unicode box drawing characters have been implemented (TASK-0014).

Flag emojis were previously disabled in horizontal mode due to Terminal.app rendering bugs causing:
- Blank lines appearing between spacecraft names and signals
- Column separator `|` misalignment

Text flags `[US]` are currently used as a workaround.

## Acceptance Criteria

- [ ] Test flag emojis with current box drawing implementation
- [ ] Try different width calculations (1 vs 2 character width)
- [ ] Test across multiple terminals (Terminal.app, iTerm2, VS Code)
- [ ] If working: enable flag emojis in horizontal mode
- [ ] If not working: document findings and keep text flag fallback

## Testing Approach

1. Enable flag emojis in horizontal mode temporarily
2. Test rendering with new box drawing characters
3. Document terminal-specific behavior
4. Determine if a terminal detection strategy is needed

## Related

- [[NOTE-0011]] - Original note (archived)
- [[TASK-0014]] - Unicode box drawing (done)
- [[TASK-0006]] - Column alignment (archived)
