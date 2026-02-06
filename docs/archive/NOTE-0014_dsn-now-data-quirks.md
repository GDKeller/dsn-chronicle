---
type: note
status: processed
created: 2026-02-01
tags: [dsn, data-source, edge-cases, reference]
spawned:
  - "[[REFE-0006]]"
---

# DSN Now Data Quirks

Notes from the official DSN Now visualizer documentation about data source behavior and edge cases.

## Data Characteristics

- Real-time data from DSN ground stations
- 5-second refresh interval
- Reflects actual activity, not scheduled communication sessions

## Known Anomalies

### Global Downtime

If all antennas at one or more complexes show no activity, it may be:
- A scheduled "global downtime" maintenance activity
- A temporary glitch in the data pipeline to DSN Now

### False Lock-Ons

In off-nominal scenarios (e.g., recovering a spacecraft in safe mode), an antenna may incorrectly report receiving data from a spacecraft. The ground station may "lock on" to a signal from a different spacecraft and misidentify it.

**Particularly common at Mars** where multiple spacecraft are within field of view of a single DSN antenna. Example: attempts to recover Opportunity Rover (MERB) may appear successful when the antenna has actually locked onto MRO, MAVEN, or another Mars orbiter.

When this occurs, engineers ask the antenna to "drop lock" and continue searching.

### Test Spacecraft

Engineers conduct system tests that trigger data flows suggesting communication with non-existent spacecraft. Known test identifiers:
- `DOUG`
- `SHAN`

These names help engineers track test data through DSN subsystems.

### Phantom Spacecraft

Testing legacy hardware customized for finished missions may cause defunct spacecraft to appear on DSN Now (e.g., Cassini).

## Further Reading

- [DSN Website](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/deep-space-network/)
- [Canberra Deep Space Communications Center](https://www.cdscc.nasa.gov/)
- [Madrid Deep Space Communications Center](https://www.mdscc.nasa.gov/)
- [DESCANSO Design and Performance Summary Series](https://descanso.jpl.nasa.gov/DPSummary/summary.html)
