---
type: note
status: inbox
created: 2026-01-26
tags: [tui, node, future, ink]
---

# Node.js TUI with Ink

## Vision

In addition to the Python CLI, create a more interactive TUI (Terminal User Interface) using Node.js and the Ink framework.

## Why Node/Ink?

- **Ink**: React-like components for terminal UIs
- Rich ecosystem of TUI components
- Better interactivity (keyboard navigation, live updates)
- Could share some code/data with Spaceboard (if web-based)

## Potential Features

- Real-time updates without screen clearing
- Keyboard navigation between dishes/stations
- Expandable/collapsible sections
- Search/filter spacecraft
- Historical data browsing
- Sparkline graphs for data rates

## Resources

- [Ink](https://github.com/vadimdemedes/ink) - React for CLI
- [ink-table](https://github.com/maticzav/ink-table) - Table component
- [ink-spinner](https://github.com/vadimdemedes/ink-spinner) - Loading spinners
- [Blessed](https://github.com/chjj/blessed) - Alternative (older but powerful)

## Relationship to Python CLI

- Python CLI: Data collection, archival, simple display
- Node TUI: Rich interactive viewing experience
- Both read from same SQLite database
