---
type: task
status: backlog
priority: 4
created: 2026-02-08
tags: [feature, infrastructure, research]
---

# TASK-0029: Research remote TUI streaming for end users

## Description

Investigate approaches for running the TUI on a server and allowing end users to "watch" the live terminal output remotely without installing the package. The goal is a zero-install experience where users stream the DSN Chronicle display directly to their terminal.

## Approaches to Evaluate

- **SSH + tmux read-only**: users SSH in, auto-attach to a read-only tmux session
- **HTTP chunked stream**: `curl -N https://host/live` streams raw ANSI output to the terminal
- **WebSocket stream**: thin CLI client connects via WebSocket for better reconnection/buffering
- **ttyd / gotty**: web-browser-based terminal viewer (not CLI, but low friction)

## Key Questions

- Which approach best fits a "zero install" CLI experience?
- How to handle screen snapshots so late-joining viewers see the current state immediately?
- What are the hosting/resource implications of broadcasting to N concurrent viewers?
- How does the pseudo-terminal capture integrate with the existing Textual TUI?
- Is there a meaningful latency difference between approaches?

## Acceptance Criteria

- [ ] Document pros/cons of each approach
- [ ] Prototype the most promising option
- [ ] Determine hosting requirements (VPS, bandwidth, etc.)
- [ ] Confirm terminal rendering fidelity (colors, unicode, layout) for remote viewers
