---
type: task
status: backlog
priority: 3
created: 2026-02-08
tags: [cli, docs, ux]
---

# TASK-0028: Update --help text for accuracy and clarity

## Description

Review and update the CLI `--help` output across all subcommands to ensure it accurately reflects current behavior, uses clear language, and documents defaults (including the new no-args default of `live -H -c`).

## Areas to Review

- Top-level help: document that running without a subcommand defaults to `live -H -c`
- `live` subcommand: verify all flag descriptions match current behavior
- `export-rates` / `export-csv` / `archive`: verify descriptions and defaults
- Examples section in epilog: ensure examples are up to date
- Consistency of flag naming and description style

## Acceptance Criteria

- [ ] Top-level help mentions default behavior when run without args
- [ ] All flag descriptions are accurate and concise
- [ ] Examples in epilog reflect current usage patterns
- [ ] Default values shown in help text match actual defaults
- [ ] Consistent wording style across all subcommands
