---
type: epic
status: planning
created: 2026-02-12
---

# EPIC-0004: Capture full DSN XML data for archival-quality database

Expand the parser, database schema, and collector to store **all** attributes
present in the DSN Now XML responses, so the SQLite database serves as a
complete archival copy of every fetched snapshot.

## Context

Currently we only extract `spacecraft`, `dataRate`, and `signalType` from
`downSignal`/`upSignal` elements where `signalType="data"` and `dataRate > 0`.
The XML contains significantly more information that is discarded:

### Station attributes (`<station>` — self-closing, sibling of `<dish>`)
- `name` — short code: `"gdscc"`, `"mdscc"`, `"cdscc"`
- `friendlyName` — `"Goldstone"`, `"Madrid"`, `"Canberra"`
- `timeUTC` — millisecond epoch timestamp
- `timeZoneOffset` — offset in milliseconds (e.g. `"-28800000.0"`)

### Dish attributes (`<dish>` — container for signals and targets)
- `name` — e.g. `"DSS14"`, `"DSS25"`
- `azimuthAngle` — integer degrees (0–360)
- `elevationAngle` — integer degrees (0–90)
- `windSpeed` — integer or **empty string** when dish is stowed
- `isMSPA`, `isArray`, `isDDOR` — boolean strings (`"true"`/`"false"`)
- `activity` — free text (e.g. `"Spacecraft Telemetry, Tracking, and Command"`,
  `"Antenna Calibration"`, `"Science Radar Astronomy"`)

### Signal attributes (`<upSignal>` / `<downSignal>` — self-closing)
- `active` — boolean string
- `signalType` — `"data"`, `"carrier"`, `"ranging"`, `"none"`
- `dataRate` — bps (can be non-zero even when `signalType="none"`)
- `frequency` — currently always `"0"` in public API (possibly redacted)
- `band` — `"S"`, `"X"`, `"K"`, `"Ka"`
- `power` — dBm (e.g. `"-480"` to `"18"`)
- `spacecraft` — callsign string
- `spacecraftID` — negative integer string

### Target attributes (`<target>` — self-closing, child of `<dish>`)
- `name` — spacecraft name or sentinel (`"DSS"`, `"DSN"`, `"GBRA"` for non-spacecraft)
- `id` — positive integer (`99` is sentinel for non-spacecraft targets)
- `uplegRange`, `downlegRange` — km (`-1` = not applicable)
- `rtlt` — round-trip light time in seconds (`-1` = not applicable)

### Timestamp (`<timestamp>` — text element)
- Millisecond epoch timestamp, sibling of `<station>` and `<dish>`

## XML Structure

The XML is **flat**, not hierarchically nested:

```xml
<dsn>
    <station name="gdscc" friendlyName="Goldstone" .../>
    <dish name="DSS14" ...>
        <downSignal .../>
        <upSignal .../>
        <target .../>
    </dish>
    <dish name="DSS25" ...>...</dish>
    <station name="mdscc" friendlyName="Madrid" .../>
    <dish name="DSS53" ...>...</dish>
    ...
    <timestamp>1770904068000</timestamp>
</dsn>
```

Station-to-dish association is **positional**: each `<dish>` belongs to the most
recently preceding `<station>` sibling. The parser must track this.

## Known Data Quirks

| Quirk | Detail |
|-------|--------|
| `windSpeed=""` | Empty string on stowed/maintenance dishes — must handle as NULL |
| `frequency` always `"0"` | Possibly redacted in public API; store anyway |
| Non-zero `dataRate` with `signalType="none"` | e.g. KPLO: `signalType="none"`, `dataRate="8194"` |
| Duplicate identical signals | Same dish can have two identical `<downSignal>` elements |
| `target.id=99` sentinel | Non-spacecraft targets: DSS (stowed), DSN (calibration), GBRA (radar) |
| Range/RTLT `-1` sentinel | Means "not applicable" — store as-is or map to NULL |
| `band` changes between polls | SOHO observed switching S→X→S across consecutive polls |
| Multiple signals per dish | Different bands (JWST: S + K) or different spacecraft (MSPA: M01O + TGO) |

## Schema Approach

**Hybrid normalized** with 5 new `archive_`-prefixed tables. The existing
`observations` table remains untouched.

| Table | Rows/Snapshot | Description |
|-------|--------------|-------------|
| `archive_snapshots` | 1 | Timestamp, fetched_at, compressed raw XML blob |
| `archive_stations` | 3 | Station attributes per snapshot |
| `archive_dishes` | ~15 | Dish attributes per snapshot |
| `archive_signals` | ~30 | All signals (up + down), unfiltered |
| `archive_targets` | ~15 | Target metadata per dish |

Deduplication is at the **snapshot level**: `UNIQUE(timestamp)` on
`archive_snapshots`. If the API returns the same timestamp on consecutive polls,
the entire snapshot is skipped. Within a snapshot, all rows are inserted in a
single transaction.

### Raw XML Storage

Store zlib-compressed raw XML per snapshot (~1 KB compressed, ~17 MB/day) as a
safety net for parser bugs and future schema evolution. Disable with
`--no-raw-xml` CLI flag.

### Data Volume

| Period | Structured | + Raw XML | Total |
|--------|-----------|-----------|-------|
| Day | ~143 MB | +17 MB | ~160 MB |
| Month | ~4.3 GB | +0.5 GB | ~4.8 GB |
| Year | ~52 GB | +6 GB | ~58 GB |

### Performance

- WAL mode for concurrent read/write
- `PRAGMA synchronous = NORMAL`
- `PRAGMA foreign_keys = ON`
- ~64 rows inserted per snapshot in a single transaction — trivial for SQLite

## Goals

- Database becomes a faithful mirror of every XML snapshot
- No data is silently dropped
- Existing functionality (TUI display, rate export) remains unaffected
- Schema migration path from current DB to expanded schema
- Raw XML preserved as audit trail / re-parse safety net
- Archive command (`dsn-chronicle archive`) backfills new tables

## Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| NASA adds new XML attributes | Medium | Raw XML blob safety net; parser uses `.get()` with defaults |
| Disk exhaustion on constrained systems | Medium | Document growth rates; `--no-raw-xml` flag |
| Existing test regression | High | Each task must pass all existing pytest tests |
| SQLite file locking with concurrent access | Low | WAL mode; document for users |
| Duplicate signals within a snapshot | Medium | Ordinal position or composite key |

## Tasks

| Task | Summary | Depends On | Status |
|------|---------|------------|--------|
| TASK-0030 | Design expanded DB schema → produce ADR | — | backlog |
| TASK-0031 | Add full XML data models (dataclasses) | — | backlog |
| TASK-0032 | Expand parser to extract all attributes | 0031 | backlog |
| TASK-0033 | Expand storage layer (schema, migration, WAL) | 0030, 0031 | backlog |
| TASK-0034 | Integrate full capture into collector | 0032, 0033 | backlog |
| TASK-0035 | Tests (incremental + final integration pass) | 0034 | backlog |
| TASK-0036 | Update archive command to backfill new tables | 0034 | backlog |
| TASK-0037 | Archival export & XML extraction commands (follow-on) | 0036 | backlog |
