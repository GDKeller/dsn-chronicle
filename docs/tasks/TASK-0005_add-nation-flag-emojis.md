---
type: task
status: backlog
priority: 3
created: 2026-01-24
tags: [feature, ui, terminal]
blocked_by: []
parent:
---
# Add nation flag emojis to DSN live view

## Description

Add nation flag emojis to the terminal display in `collect_rates.py` to visually indicate which country or space agency each spacecraft belongs to. This will make it easier to see the international nature of deep space exploration at a glance.

**File:** `collect_rates.py`
**Data Source:** `data/spacecraft.json` (contains `centerOrAgency` field)

## Acceptance Criteria

- [ ] Create agency-to-flag mapping dictionary
- [ ] Look up spacecraft agency from `spacecraft.json` data
- [ ] Display flag emoji next to spacecraft name in terminal output
- [ ] Handle unknown/missing agencies gracefully (no flag or generic indicator)
- [ ] Ensure terminal encoding supports emoji output

## Notes

### Agency to Flag Mapping

| Agency | Country/Region | Flag Emoji |
|--------|----------------|------------|
| NASA, NASA/JPL, NASA/GSFC, NASA/ARC, NASA/APL | United States | 🇺🇸 |
| ESA | European Space Agency | 🇪🇺 |
| JAXA | Japan | 🇯🇵 |
| ISRO | India | 🇮🇳 |
| CNSA | China | 🇨🇳 |
| Roscosmos | Russia | 🇷🇺 |
| CSA | Canada | 🇨🇦 |
| DLR | Germany | 🇩🇪 |
| CNES | France | 🇫🇷 |
| ASI | Italy | 🇮🇹 |
| UKSA | United Kingdom | 🇬🇧 |
| KARI | South Korea | 🇰🇷 |
| UAE/MBRSC | United Arab Emirates | 🇦🇪 |
| Blue Origin | United States (commercial) | 🇺🇸 |
| SpaceX | United States (commercial) | 🇺🇸 |
| Rocket Lab | United States/New Zealand | 🇺🇸 |
| NOAA/NASA | United States (joint) | 🇺🇸 |
| ESA/JAXA | Joint mission | 🇪🇺🇯🇵 |

### Implementation

1. Load `spacecraft.json` at startup (already loaded as `spacecraft_names`)
2. Create a separate mapping from callsign to agency, or extend existing data structures
3. Create `AGENCY_FLAGS` constant mapping agency strings to flag emojis
4. Update `format_dish_block()` function to include flag in spacecraft display
5. Handle joint missions (e.g., ESA/JAXA) by showing multiple flags or primary agency

### Example Output

Current:
```
    ↓ Curiosity 8.00 kb/s
```

With flags:
```
    ↓ 🇺🇸 Curiosity 8.00 kb/s
    ↓ 🇯🇵 MMX 2.00 kb/s
    ↓ 🇪🇺 JUICE 4.50 kb/s
```

### References

- `docs/reference/REFE-0003_spacecraft-callsigns.md` - Complete spacecraft/agency listing
- `data/spacecraft.json` - Spacecraft metadata with `centerOrAgency` field
