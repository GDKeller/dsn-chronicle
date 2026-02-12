---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: []
---

# TASK-0031: Add data models for full XML representation

Create dataclasses in `core/models.py` to represent the complete XML structure.
These models are the in-memory representation used between parsing and storage.

## Models

- **`Snapshot`** — timestamp (datetime), fetched_at (datetime), list of stations
- **`Station`** — name, friendlyName, timeUTC, timeZoneOffset, list of dishes
- **`Dish`** — name, azimuthAngle, elevationAngle, windSpeed (Optional[float]),
  isMSPA, isArray, isDDOR, activity, list of signals, list of targets
- **`Signal`** — direction (`"up"`/`"down"`), active (bool), signalType, dataRate,
  frequency, band, power, spacecraft, spacecraftID
- **`Target`** — name, id, uplegRange, downlegRange, rtlt

## Design Notes

- `windSpeed` is `Optional[float]` — XML sends empty string for stowed dishes
- `frequency` is `Optional[float]` — currently always 0 in public API, store anyway
- Range/RTLT fields use `Optional[float]` — `-1` sentinel should map to `None`
- Boolean fields (`active`, `isMSPA`, etc.) are Python `bool` (parsed from string)
- All numeric fields use safe parsing with defaults for missing/malformed values

## Constraints

- Existing `TimeSeriesObservation` and `SpacecraftRates` must remain unchanged
- New models should not import from or depend on storage layer
- Models should be simple dataclasses — no database awareness

## Acceptance Criteria

- [ ] All 5 dataclasses defined with full type hints
- [ ] `Optional` used for fields that can be NULL/missing
- [ ] Sentinel values (`-1`, empty string) handled at model level or documented
- [ ] Existing `TimeSeriesObservation` and `SpacecraftRates` unchanged
- [ ] All existing pytest tests still pass
