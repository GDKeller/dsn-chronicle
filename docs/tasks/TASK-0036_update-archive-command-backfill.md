---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0034]
---

# TASK-0036: Update archive command to backfill archival tables

The existing `dsn-chronicle archive --dir ./xml_archive` command reads XML files
from disk and populates the `observations` table. After EPIC-0004, it must also
populate the new `archive_*` tables so that historical XML files can be ingested
into the full archival schema.

## Changes

Update the archive command in `cli.py` to:

1. Read each XML file from the specified directory
2. Parse with `parse_xml_timeseries()` → insert into `observations` (existing path)
3. **NEW**: Parse with `parse_xml_full()` → insert into `archive_*` tables
4. Pass the raw XML bytes for compressed blob storage

## Considerations

- The archive command processes many files sequentially — batch inserts within
  transactions for performance (one transaction per file, not per row)
- Some archived XML files may predate schema changes — the parser must handle
  missing attributes gracefully
- Progress reporting: show file count / total as files are processed
- Deduplication: if the same XML file is imported twice, the UNIQUE constraint
  on `archive_snapshots.timestamp` prevents duplicates

## Acceptance Criteria

- [ ] `dsn-chronicle archive --dir` populates both `observations` and `archive_*` tables
- [ ] Raw XML bytes stored compressed per snapshot
- [ ] Duplicate imports silently skipped
- [ ] Missing/malformed attributes in older XML files handled gracefully
- [ ] All existing pytest tests still pass
