---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
---

# TASK-0032: Expand XML parser to extract all attributes

Update `client/parser.py` to extract every attribute from the DSN XML, not just
the filtered data-rate signals. This means:

- Parse station elements (timeUTC, timeZoneOffset)
- Parse all dish attributes (azimuth, elevation, windSpeed, MSPA/array/DDOR, activity)
- Parse **all** signal elements regardless of signalType or dataRate value
- Parse target elements (ranges, rtlt)

Add a new parsing function (e.g., `parse_xml_full`) that returns the full-fidelity
models from TASK-0031. The existing `parse_xml_timeseries` and `parse_xml_content`
functions must remain unchanged for backward compatibility.
