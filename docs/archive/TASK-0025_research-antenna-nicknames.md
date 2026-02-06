---
type: task
status: done
priority: 3
created: 2026-02-06
completed: 2026-02-06
tags: [dsn, antennas, naming, research]
parent: "[[EPIC-0003]]"
---

# TASK-0025: Research DSN antenna nicknames and friendly names

## Description

Research alternative/friendly names for DSN antennas beyond the standard "DSS XX" format.

## Research Questions

- What nicknames exist for each antenna?
- Are they official NASA designations or informal names?
- Which format do operators/enthusiasts prefer?
- Are there historical names (e.g., "Mars Antenna" for DSS14)?

## Research Findings

### Official Sources Consulted

- NASA.gov DSN documentation
- GDSCC.nasa.gov (Goldstone official site)
- CDSCC.nasa.gov (Canberra official site)
- MDSCC.nasa.gov (Madrid official site)

### Confirmed Official Nicknames

#### Goldstone (GDSCC)

| Antenna | Nickname | Status | Source | Notes |
|---------|----------|--------|--------|-------|
| **DSS14** | **Mars Antenna** | **Operational** | [NASA](https://www.nasa.gov/image-article/mars-antenna-big-antenna/) | Named March 18, 1966 after receiving first signals from Mariner 4's Mars flyby. Official NASA designation. |
| DSS12 | Echo Station | Operational (34m) | [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/) | Station name from Project Echo (1960). Site name, not antenna nickname. |
| DSS13 | Venus Station | R&D Station | [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/) | Named for Venus Radar Experiment (1962). Research station. |
| DSS15 | Uranus | Decommissioned 2018 | [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/) | Named for Voyager 2 Uranus encounter (1986). |
| DSS27/28 | Gemini Station | DSS28 educational | [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/) | Named for Gemini constellation (twin antennas). |
| DSS24/25/26 | (Apollo Valley) | Operational | [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/) | Site name only, no individual antenna nicknames. |

#### Canberra (CDSCC)

| Antenna | Nickname | Status | Source | Notes |
|---------|----------|--------|--------|-------|
| **DSS43** | (none verified) | **Operational** | [CDSCC](https://www.cdscc.nasa.gov/Pages/Antennas/dss43.html) | No official nickname. Informally "the big dish". Largest steerable antenna in Southern Hemisphere. |
| DSS34/35/36 | (none) | Operational | [CDSCC](https://www.cdscc.nasa.gov/Pages/antennas.html) | No nicknames found. |

#### Madrid (MDSCC)

| Antenna | Nickname | Status | Source | Notes |
|---------|----------|--------|--------|-------|
| **DSS63** | (none verified) | **Operational** | [MDSCC](https://www.mdscc.nasa.gov/index.php/en/dss-63-2/) | No official nickname verified. Unconfirmed claim of "Nieve" (snow) exists but not in official sources. |
| DSS53/54/55/56/65 | (none) | Operational | [MDSCC](https://www.mdscc.nasa.gov/index.php/en/introduction/) | No nicknames found. |

### Key Findings (Expanded Search)

**Two verified official nicknames** found for currently operational antennas:

1. **DSS14 "Mars Antenna"** (Goldstone)
   - Official NASA designation (used in NASA publications)
   - Historical significance (first signal from Mars spacecraft, 1966)
   - Already present in `data/antennas.json`

2. **DSS43 "Ballima"** (Canberra) - NEW FINDING
   - Aboriginal name meaning "very far away"
   - Official name from opening ceremony plaque (April 13, 1973)
   - Named by Prime Minister Whitlam at dedication
   - Source: [Official plaque](https://readtheplaque.com/plaque/deep-space-station-43-ballima), [Honeysuckle Creek historical archive](https://honeysucklecreek.net/other_stations/tidbinbilla/DSS-43_rationale.html)

**Unverified/Historical names found:**
- DSS63 "Nieve" (Spanish for "snow") - mentioned in some sources but not verified in official MDSCC documentation
- DSS66 "La Dino" (Madrid) - Apollo-era antenna, now decommissioned
- DSS42 "Weemala" (Canberra) - Aboriginal for "a distant view", decommissioned 2000

### Recommendation

Add DSS43 "Ballima" to `data/antennas.json` - this is a verified official name from the dedication plaque.

## Acceptance Criteria

- [x] Document nicknames for all operational antennas
- [x] Note which names are official vs informal
- [x] Identify source for each name
- [x] Update antennas.json schema documentation if needed (no changes needed)

## Deliverable

**Result:** Two verified official nicknames found:
1. DSS14 "Mars Antenna" - already in `data/antennas.json`
2. DSS43 "Ballima" - added to `data/antennas.json`

Full research documented in [[REFE-0007]].

## Related

- [[NOTE-0016]] - Original note
- [[TASK-0026]] - Populate antenna names (blocked by this)
