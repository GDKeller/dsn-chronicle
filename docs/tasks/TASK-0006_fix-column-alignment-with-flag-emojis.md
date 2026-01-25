---
type: task
status: done
created: 2026-01-24
tags: [ui, emoji, terminal]
---

# TASK-0006: Fix column alignment when flag emojis are displayed

## Problem

In Terminal.app (macOS), the `|` column separators are misaligned on lines that display flag emojis. The flags render correctly as images, but cause horizontal shifting because the terminal treats them as a different character width than the code assumes.

This does not occur in Tabby, where flag emojis render as regional indicator letters (fixed-width).

## Root Cause

Flag emojis are typically rendered as double-width characters in terminals that support them, but the current formatting code doesn't account for this. When calculating string padding/alignment, Python's `len()` counts the emoji as 2 characters (the regional indicator pair), but the terminal renders it as a single double-width glyph.

## Acceptance Criteria

- [x] Columns remain vertically aligned regardless of flag emoji presence
- [x] Works correctly in both Terminal.app (emoji-rendering) and Tabby (non-rendering)
- [x] No visual regression in either terminal

## Solution

Used `wcwidth` library to calculate actual terminal display width:

1. Added `visible_width()` function - calculates display width accounting for ANSI codes and emoji
2. Added `pad_to_width()` function - pads strings to target visible width
3. Updated `display_dsn_data_horizontal()` to use new width functions
4. Added `wcwidth>=0.2.0` to requirements.txt
5. Added 8 tests for width calculation functions
