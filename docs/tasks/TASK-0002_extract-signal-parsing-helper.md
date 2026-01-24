---
type: task
status: backlog
priority: 2
created: 2026-01-24
tags: [refactor, python]
---
# Extract shared signal parsing helper function

## Description

The same signal extraction pattern is repeated across multiple functions in `collect_rates.py`:
- `parse_xml_timeseries()` (line 290)
- `parse_xml_content()` (line 352)
- `format_dish_block()` (line 425)
- `display_dsn_data()` (line 689)

This results in duplicated code that should be consolidated into a shared helper.

## Acceptance Criteria

- [ ] Create a shared helper function `extract_signals()`
- [ ] Replace all duplicated signal parsing code with calls to the helper
- [ ] Ensure all existing functionality still works
- [ ] Reduce total lines of code by ~100 lines

## Implementation

```python
def extract_signals(dish_element, direction: str) -> Iterator[tuple[str, float, str]]:
    """Yield (spacecraft, rate, signal_type) for valid signals."""
    tag = "downSignal" if direction == "down" else "upSignal"
    for signal in dish_element.findall(tag):
        spacecraft = signal.get("spacecraft")
        data_rate = signal.get("dataRate")
        signal_type = signal.get("signalType", "")
        if spacecraft and data_rate:
            try:
                rate = float(data_rate)
                if rate > 0:
                    yield spacecraft, rate, signal_type
            except ValueError:
                continue
```

## Source

Identified in code review: `docs/archive/COLLECT_RATES_REVIEW.md`
