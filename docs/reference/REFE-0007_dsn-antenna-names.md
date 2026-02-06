---
type: reference
created: 2026-02-06
tags: [dsn, antennas, naming, reference]
---

# REFE-0007: DSN Antenna Names and Nicknames

Reference document for DSN antenna names, nicknames, and identifiers.

## Official Naming Convention

DSN antennas are officially designated as **Deep Space Stations (DSS)** followed by a number:
- **10s-20s**: Goldstone, California, USA
- **30s-40s**: Canberra, Australia
- **50s-60s**: Madrid, Spain

## Verified Nicknames (Operational Antennas)

These nicknames are confirmed from official sources and are used in `data/antennas.json`.

| Antenna | Nickname | Complex | Size | Source | Notes |
|---------|----------|---------|------|--------|-------|
| **DSS14** | **Mars Antenna** | Goldstone | 70m | [NASA](https://www.nasa.gov/image-article/mars-antenna-big-antenna/) | Named March 18, 1966 after receiving first signals from Mariner 4's historic Mars flyby. Official NASA designation. |
| **DSS43** | **Ballima** | Canberra | 70m | [Official Plaque](https://readtheplaque.com/plaque/deep-space-station-43-ballima), [Honeysuckle Creek](https://honeysucklecreek.net/other_stations/tidbinbilla/DSS-43_rationale.html) | Aboriginal name meaning "very far away". Named at opening ceremony April 13, 1973 by Prime Minister Whitlam. |

## Unverified Nicknames

These names appear in some sources but could not be verified in official documentation.

| Antenna | Nickname | Complex | Size | Status | Source | Notes |
|---------|----------|---------|------|--------|--------|-------|
| DSS63 | Nieve | Madrid | 70m | Operational | Search results, unconfirmed | Spanish for "snow". Mentioned in web searches referencing MDSCC but not found on official mdscc.nasa.gov pages. Requires further verification. |

## Historical Nicknames (Decommissioned Antennas)

These antennas are no longer operational but their names are documented for historical reference.

### Canberra (CDSCC)

| Antenna | Nickname | Size | Years Active | Source | Notes |
|---------|----------|------|--------------|--------|-------|
| DSS42 | Weemala | 26m→34m | 1965-2000 | [Honeysuckle Creek](https://honeysucklecreek.net/other_stations/tidbinbilla/DSS-43_rationale.html) | Aboriginal name meaning "a distant view". Original Tidbinbilla antenna, dismantled due to metal fatigue. Quadripod preserved at visitor center. |

### Madrid (MDSCC)

| Antenna | Nickname | Size | Years Active | Source | Notes |
|---------|----------|------|--------------|--------|-------|
| DSS66 | La Dino | 26m | 1965-2008 | [Spanish Wikipedia](https://es.wikipedia.org/wiki/Complejo_de_Comunicaciones_de_Espacio_Profundo_de_Madrid) | Apollo-era antenna originally at Fresnedillas de la Oliva (1965), later moved to Robledo. Supported Apollo 11 mission. Neil Armstrong acknowledged its vital role in the moon landing. |

## Station/Site Names (Goldstone)

These are location names, not individual antenna nicknames:

| Station | Antennas | Origin | Status |
|---------|----------|--------|--------|
| Pioneer | DSS-11 | First deep space station (1958) | Decommissioned 1981, National Historic Monument |
| Echo | DSS-12 | Project Echo balloon communications (1960) | Operational |
| Venus | DSS-13 | Venus Radar Experiment (1962) | R&D station |
| Mars | DSS-14 | Mariner 4 Mars flyby (1966) | Operational |
| Uranus | DSS-15 | Voyager 2 Uranus encounter (1986) | Decommissioned 2018 |
| Apollo | DSS-16 | Apollo moon missions | Decommissioned |
| Apollo Valley | DSS-24/25/26 | BWG cluster location | Operational |
| Gemini | DSS-27/28 | Twin antennas (Gemini constellation) | DSS-27 operational, DSS-28 educational |

## Operational Antennas Without Verified Nicknames

### Canberra (CDSCC)

| Antenna | Size | Type | Notes |
|---------|------|------|-------|
| DSS34 | 34m | BWG | No nickname |
| DSS35 | 34m | BWG | No nickname |
| DSS36 | 34m | BWG | No nickname |

### Madrid (MDSCC)

| Antenna | Size | Type | Notes |
|---------|------|------|-------|
| DSS53 | 34m | BWG | No nickname (newest antenna, 2021) |
| DSS54 | 34m | BWG | No nickname |
| DSS55 | 34m | BWG | No nickname |
| DSS56 | 34m | BWG | No nickname (commissioned 2021) |
| DSS65 | 34m | HEF | No nickname |

### Goldstone (GDSCC)

| Antenna | Size | Type | Notes |
|---------|------|------|-------|
| DSS24 | 34m | BWG | Part of Apollo Valley cluster, no individual nickname |
| DSS25 | 34m | BWG | Part of Apollo Valley cluster, no individual nickname |
| DSS26 | 34m | BWG | Part of Apollo Valley cluster, no individual nickname |

## Summary for antennas.json

**In `data/antennas.json`:**
- **DSS14**: "Mars Antenna" ✓
- **DSS43**: "Ballima" ✓

**Not added (requires verification or decommissioned):**
- DSS63 "Nieve" - unverified in official sources, needs further research
- DSS42 "Weemala" - decommissioned, not in DSN Now
- DSS66 "La Dino" - decommissioned, not in DSN Now

## Future Research

To verify DSS63 "Nieve":
- Contact MDSCC/INTA directly
- Search Spanish-language NASA publications
- Look for dedication ceremony documentation from 1973-1974
- Check DESCANSO technical publications

## Sources Consulted

### Official NASA Sources
- [NASA DSN Overview](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/antennas-of-the-dsn/)
- [NASA - Mars Antenna Article](https://www.nasa.gov/image-article/mars-antenna-big-antenna/)
- [GDSCC Official Site](https://www.gdscc.nasa.gov/)
- [GDSCC History](https://www.gdscc.nasa.gov/index.php/history/)
- [GDSCC Antennas](https://www.gdscc.nasa.gov/index.php/antennas/)
- [CDSCC Official Site](https://www.cdscc.nasa.gov/)
- [CDSCC Antennas](https://www.cdscc.nasa.gov/Pages/antennas.html)
- [CDSCC DSS-43](https://www.cdscc.nasa.gov/Pages/Antennas/dss43.html)
- [MDSCC Official Site](https://www.mdscc.nasa.gov/)
- [MDSCC History](https://www.mdscc.nasa.gov/index.php/en/history/)
- [MDSCC DSS-63](https://www.mdscc.nasa.gov/index.php/en/dss-63-2/)

### Historical/Community Sources
- [Honeysuckle Creek - DSS-43 Rationale](https://honeysucklecreek.net/other_stations/tidbinbilla/DSS-43_rationale.html)
- [Honeysuckle Creek - Tidbinbilla Today](https://honeysucklecreek.net/other_stations/tidbinbilla/cdscc_today.html)
- [Read the Plaque - DSS-43 Ballima](https://readtheplaque.com/plaque/deep-space-station-43-ballima)
- [Spanish Wikipedia - MDSCC](https://es.wikipedia.org/wiki/Complejo_de_Comunicaciones_de_Espacio_Profundo_de_Madrid)

## Related

- [[TASK-0025]] - Research task
- [[EPIC-0003]] - Antenna data/display epic
- [[NOTE-0016]] - Original idea
