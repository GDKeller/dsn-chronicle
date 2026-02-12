---
type: task
status: backlog
priority: 3
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0036]
---

# TASK-0037: Add archival export and XML extraction commands (follow-on)

Add new CLI subcommands for exporting data from the archival tables and
extracting stored raw XML. This is a follow-on task — not required for the
EPIC-0004 MVP but planned for after the core pipeline is complete.

## Proposed Commands

### `dsn-chronicle extract-xml`

Extract raw XML snapshots from the database:

```
dsn-chronicle extract-xml --timestamp "2026-02-12T03:14:00Z"
dsn-chronicle extract-xml --range "2026-02-12T00:00:00Z" "2026-02-12T01:00:00Z" --output-dir ./extracted/
```

- Decompress `raw_xml_gz` blobs and write to stdout or files
- Useful for debugging, re-processing, or sharing specific snapshots

### `dsn-chronicle export-archive`

Export archival data as CSV for analysis:

```
dsn-chronicle export-archive dishes --range "2026-02-12" "2026-02-13" -o dishes.csv
dsn-chronicle export-archive signals --spacecraft JWST -o jwst_signals.csv
dsn-chronicle export-archive targets --range "2026-02-12" "2026-02-13" -o targets.csv
```

- Time-range and spacecraft filtering
- CSV output with headers

### `dsn-chronicle db-stats`

Show database size and content summary:

```
dsn-chronicle db-stats
```

Output:
- DB file size
- Row counts per table
- Oldest/newest snapshot timestamps
- Estimated growth rate

## Acceptance Criteria

- [ ] `extract-xml` retrieves and decompresses stored XML
- [ ] `export-archive` produces filtered CSV from archival tables
- [ ] `db-stats` shows useful database metrics
- [ ] All existing pytest tests still pass
