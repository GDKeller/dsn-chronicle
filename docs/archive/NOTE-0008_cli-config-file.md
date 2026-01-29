---
type: note
status: processed
created: 2026-01-26
spawned:
  - "[[TASK-0015]]"
tags: [cli, config, ux]
---

# CLI Configuration File

> **Note**: This NOTE spawned [[TASK-0015]] on 2026-01-26.

## Idea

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
```

## Implementation Options

1. **Python stdlib**: `configparser` for INI format
2. **TOML**: Modern, readable (needs `tomllib` in 3.11+ or `toml` package)
3. **YAML**: Common but needs external package
4. **JSON**: Built-in but less human-friendly

## Priority

Low - nice to have for power users, but CLI flags work fine for now.
