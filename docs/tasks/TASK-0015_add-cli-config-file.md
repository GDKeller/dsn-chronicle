---
type: task
status: backlog
priority: 3
created: 2026-01-26
tags: [cli, config, ux]
---

# TASK-0015: Add CLI configuration file support

## Description

Allow users to set default CLI flags via a config file instead of typing them every time.

## Possible Locations

```
~/.config/dsn-chronicle/config.toml
~/.dsn-chronicle.toml
./.dsn-chronicle.toml  (project-local)
```

## Example Config

```toml
[live]
horizontal = true
color = true
text-flags = false
db = "~/data/dsn.db"

[display]
show-callsigns = false
short-names = true
```

## Implementation Options

1. **Python stdlib**: `configparser` for INI format
2. **TOML**: Modern, readable (needs `tomllib` in 3.11+ or `toml` package)
3. **YAML**: Common but needs external package
4. **JSON**: Built-in but less human-friendly

Recommendation: TOML with `tomllib` (Python 3.11+) or fallback to `toml` package.

## Acceptance Criteria

- [ ] Choose config file format
- [ ] Implement config file loading
- [ ] CLI flags override config file values
- [ ] Document config file options
- [ ] Support multiple config locations with precedence

## Notes

- As of 2026-02-08, running without args defaults to `live -H -c`, reducing the most common use case for a config file.

## Priority

Low - nice to have for power users, but CLI flags work fine for now. Default args further reduce urgency.
