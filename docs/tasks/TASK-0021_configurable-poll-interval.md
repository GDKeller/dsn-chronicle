---
type: task
status: backlog
priority: 2
created: 2026-01-30
tags: [cli, feature]
---

# TASK-0021: Make poll interval configurable

## Description

The poll interval is currently hardcoded to 5 seconds. Add a CLI flag to make it configurable while keeping 5s as the default.

## Implementation

Add `--interval` / `-i` flag to the live subcommand:

```bash
python collect_rates.py live -i 10    # Poll every 10 seconds
python collect_rates.py live          # Default: 5 seconds
```

## Acceptance Criteria

- [ ] Add `--interval` / `-i` flag accepting seconds (float)
- [ ] Default to 5.0 seconds
- [ ] Minimum interval of 1 second (to avoid hammering the API)
- [ ] Update status line to show configured interval
- [ ] Update POLL_INTERVAL constant usage to use the argument value
