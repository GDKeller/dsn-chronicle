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

### Signal attributes (upSignal / downSignal)
- `active` — whether the signal is active
- `signalType` — currently filtered to "data" only; also has "none", "carrier"
- `dataRate` — currently discarded when 0
- `frequency`
- `band` — S, X, K, Ka
- `power` — signal power (dBm)
- `spacecraft` / `spacecraftID`

### Dish attributes
- `azimuthAngle`, `elevationAngle`
- `windSpeed`
- `isMSPA`, `isArray`, `isDDOR`
- `activity` — e.g. "Spacecraft Telemetry, Tracking, and Command", "Science Radar Astronomy"

### Target attributes
- `name`, `id`
- `uplegRange`, `downlegRange`
- `rtlt` — round-trip light time (seconds)

### Station attributes
- `timeUTC`, `timeZoneOffset`

## Goals

- Database becomes a faithful mirror of every XML snapshot
- No data is silently dropped
- Existing functionality (TUI display, rate export) remains unaffected
- Schema migration path from current DB to expanded schema
