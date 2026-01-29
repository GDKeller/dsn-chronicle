---
type: note
status: processed
created: 2026-01-25
spawned:
  - "[[REFE-0004]]"
tags: [meta, spaceboard, scope]
---

# DSN-Chronicle and Spaceboard Relationship

> **Note**: This NOTE spawned [[REFE-0004]] on 2026-01-26.

## Context

This project (DSN-Chronicle) is specifically focused on the Deep Space Network, but it overlaps with and will eventually be assimilated into a broader project called **Spaceboard** (`~/code/spaceboard`).

## Implications

Resources (RESOs) and notes added here may not be directly DSN-related, but are valuable for the Spaceboard project. This includes:

- Space weather APIs
- Spacecraft tracking APIs
- Launch data sources
- Orbital mechanics resources
- Other space agency data feeds

## Scope Guidance

When adding RESOs or NOTEs:
- DSN-specific items belong here regardless
- Broader space data APIs/resources can be added here as a staging area
- Tag appropriately: `dsn` for DSN-specific, `spaceboard` for broader scope
- These may later migrate to Spaceboard's own docs system

## Related Project

- **Spaceboard**: `~/code/spaceboard`
- Purpose: Broader space information dashboard/aggregator
- DSN-Chronicle will likely become a module or data source for Spaceboard
