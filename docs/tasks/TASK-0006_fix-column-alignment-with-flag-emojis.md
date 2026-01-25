---
id: TASK-0006
title: Fix column alignment when flag emojis are displayed
status: backlog
created: 2026-01-24
---

# TASK-0006: Fix column alignment when flag emojis are displayed

## Problem

In Terminal.app (macOS), the `|` column separators are misaligned on lines that display flag emojis. The flags render correctly as images, but cause horizontal shifting because the terminal treats them as a different character width than the code assumes.

This does not occur in Tabby, where flag emojis render as regional indicator letters (fixed-width).

## Root Cause

Flag emojis are typically rendered as double-width characters in terminals that support them, but the current formatting code doesn't account for this. When calculating string padding/alignment, Python's `len()` counts the emoji as 2 characters (the regional indicator pair), but the terminal renders it as a single double-width glyph.

## Acceptance Criteria

- [ ] Columns remain vertically aligned regardless of flag emoji presence
- [ ] Works correctly in both Terminal.app (emoji-rendering) and Tabby (non-rendering)
- [ ] No visual regression in either terminal

## Possible Solutions

1. **Use `wcwidth` library** - Calculate actual display width of strings including emoji
2. **Pad based on display width** - Adjust padding calculations to account for emoji width
3. **Fixed-width flag field** - Reserve consistent space for flag display area

## Files to Investigate

- `collect_rates.py` - `format_dish_block()` and display functions
