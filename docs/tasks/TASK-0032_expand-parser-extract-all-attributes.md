---
type: task
status: backlog
priority: 2
created: 2026-02-12
epic: EPIC-0004
depends_on: [TASK-0031]
---

# TASK-0032: Expand XML parser to extract all attributes

Add a new parsing function to `client/parser.py` that extracts every attribute
from the DSN XML, returning the full-fidelity models from TASK-0031.

## New Function

`parse_xml_full(content: bytes, fetched_at: datetime) -> Snapshot`

This function must:

- Parse the `<timestamp>` element for snapshot timestamp
- Parse `<station>` elements for all station attributes
- **Track positional station-dish association** — the XML is flat, not nested.
  Each `<dish>` belongs to the most recently preceding `<station>` sibling
- Parse all `<dish>` attributes including azimuth, elevation, wind, flags, activity
- Parse **all** `<downSignal>` and `<upSignal>` elements regardless of signalType or dataRate
- Parse all `<target>` elements with ranges and RTLT

## Edge Cases to Handle

| Case | Handling |
|------|----------|
| `windSpeed=""` (stowed dishes) | Parse as `None`, not `0.0` |
| `frequency="0"` (always) | Store as `0.0` |
| `signalType="none"` with non-zero `dataRate` | Capture — do NOT filter |
| Duplicate identical signals on same dish | Preserve both (use list, not set) |
| `target.id="99"` (sentinel) | Store as-is |
| Range/RTLT `"-1"` (sentinel) | Map to `None` in model |
| Missing attributes on any element | Use `.get()` with sensible defaults |
| Unknown/new attributes | Ignore gracefully (no crash) |

## Backward Compatibility

The existing functions must remain unchanged:
- `extract_data_signals()` — helper for filtered data signals
- `parse_xml_timeseries()` — returns `list[TimeSeriesObservation]`
- `parse_xml_content()` — returns `SpacecraftRates`

## Acceptance Criteria

- [ ] `parse_xml_full()` returns a complete `Snapshot` model
- [ ] Positional station-to-dish association is correct
- [ ] All signal types captured (not just `signalType="data"`)
- [ ] Empty/sentinel values handled per edge case table
- [ ] Existing parser functions unchanged and still work
- [ ] All existing pytest tests still pass
- [ ] New unit tests for `parse_xml_full()` added (part of incremental testing)
