---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0031: Add data models for full XML representation

Create dataclasses (or extend existing ones) in `core/models.py` to represent
the complete XML structure:

- `Snapshot` — timestamp, list of stations
- `Station` — name, friendlyName, timeUTC, timeZoneOffset, list of dishes
- `Dish` — name, azimuth, elevation, windSpeed, flags, activity, signals, targets
- `Signal` — direction, active, signalType, dataRate, frequency, band, power, spacecraft, spacecraftID
- `Target` — name, id, uplegRange, downlegRange, rtlt

Existing `TimeSeriesObservation` and `SpacecraftRates` must remain unchanged so
current functionality is not disrupted.
