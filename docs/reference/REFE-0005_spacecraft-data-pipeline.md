---
type: reference
created: 2026-01-29
---
# Spacecraft Data Pipeline

This document describes the extraction and organization of spacecraft data from NASA source documents.

## Pipeline Overview

```
NASA Mission Set PDF (source of truth)
         ↓
    spacecraft_extract.py
         ↓
archive/mission_YYYY-MM.json (raw extraction)
         ↓
    spacecraft_master.py (optional, for comprehensive reference)
         ↓
data/spacecraft_master.json (all missions with status tracking)
         ↓
    spacecraft_build.py
         ↓
data/spacecraft.json (active missions for display)
```

## Source Documents

NASA publishes Mission Set PDFs containing spacecraft metadata. These are stored in `data/MissionSet_source/` (gitignored) and archived copies in `docs/resources/assets/`.

| Document | Archive File | Notes |
|----------|--------------|-------|
| DSN Mission Contact List (2026) | `mission_2026-01.json` | Current contact list format |
| DSN Mission Set (2020) | `mission_2020-07.json` | Legacy format with mission types |

## Extraction Scripts

### spacecraft_extract.py

Extracts table data from NASA PDFs using Camelot.

```bash
# Extract from 2026 PDF
python spacecraft_extract.py data/MissionSet_source/DSNMissionContactList_2026.pdf

# Extract from 2020 PDF (legacy format)
python spacecraft_extract.py data/MissionSet_source/DSN_Mission_Set_2020.pdf
```

The script auto-detects PDF format based on header row content.

### spacecraft_master.py

Builds comprehensive master reference merging multiple archives.

```bash
# Default: merge 2020 and 2026 archives
python spacecraft_master.py

# Custom archives
python spacecraft_master.py archive/mission_2020-07.json archive/mission_2026-01.json
```

### spacecraft_build.py

Builds `spacecraft.json` for application use.

```bash
# From archive extraction
python spacecraft_build.py --from-archive archive/mission_2026-01.json

# From existing spacecraft.json (schema migration)
python spacecraft_build.py --from-existing data/spacecraft.json
```

### archive_diff.py

Compares two mission archives to identify differences.

```bash
python archive_diff.py archive/mission_2020-07.json archive/mission_2026-01.json
```

## Data Files

### data/spacecraft.json

Core spacecraft data for the application.

```json
{
  "VGR1": {
    "fullName": "Voyager 1",
    "displayName": "Voyager 1",
    "agencies": ["JPL"]
  }
}
```

| Field | Description |
|-------|-------------|
| `fullName` | Official mission name from PDF |
| `displayName` | Short name for UI display |
| `agencies` | Array of agency codes (supports collaborations) |

### data/spacecraft_master.json

Comprehensive reference with all missions (active and historical).

```json
{
  "VGR1": {
    "acronym": "VGR1",
    "fullName": "Voyager 1",
    "displayName": "Voyager 1",
    "agencies": ["JPL"],
    "status": "active",
    "launchDate": "1977-09-05",
    "endDate": null,
    "missionType": "DS",
    "sources": ["mission_2020-07", "mission_2026-01"]
  }
}
```

| Field | Description |
|-------|-------------|
| `status` | `active`, `completed`, or `unknown` |
| `launchDate` | ISO date or null |
| `endDate` | ISO date or null |
| `missionType` | Code from mission_types.json |
| `sources` | Archive files containing this mission |

### data/agencies.json

Agency metadata including name, country, and organizational type.

```json
{
  "JPL": {
    "name": "Jet Propulsion Laboratory",
    "country": "US",
    "type": "space_agency",
    "parent": "NASA"
  }
}
```

| Field | Description |
|-------|-------------|
| `name` | Full agency name |
| `country` | ISO country code (or "EU" for ESA) |
| `type` | Organization type (see below) |
| `parent` | Parent organization (optional) |

**Agency Types:**
| Type | Description | Examples |
|------|-------------|----------|
| `space_agency` | Government space agencies | NASA centers, ESA, JAXA, ISRO |
| `commercial` | Private companies | SpaceX, Blue Origin, Rocket Lab |
| `university` | Academic institutions | Caltech, UCB, APL |
| `government` | Other government orgs | NOAA, AFRL |

### data/countries.json

Country display formats for flags.

```json
{
  "US": {
    "name": "United States",
    "emoji": "🇺🇸",
    "text": "[US]"
  }
}
```

### data/mission_types.json

Mission type codes from the 2020 PDF.

```json
{
  "DS": {
    "name": "Deep Space",
    "description": "Missions beyond Earth orbit"
  }
}
```

| Code | Name |
|------|------|
| `DS` | Deep Space |
| `NE` | Near Earth |
| `Lunar` | Lunar |
| `HEO` | High Earth Orbit |
| `LEOP` | Launch & Early Orbit Phase |
| `Grnd` | Ground |

## Archive Format

Archive files (`archive/mission_*.json`) contain raw extraction data:

```json
[
  {
    "acronym": "VGR1",
    "mission_name": "Voyager 1",
    "center_agency": "JPL",
    "mim": "...",
    "mission_manager": "..."
  }
]
```

Field names vary by PDF format:
- 2026 format: `acronym`, `mission_name`, `center_agency`
- 2020 format: `acronym`, `mission_name`, `center_agency`, `type`, `launch_date`, `end_date`

## Agency Collaborations

Missions with multiple agencies use an array:

```json
{
  "SOLAR": {
    "agencies": ["GSFC", "NOAA"]
  }
}
```

The first agency in the array is used for flag display.
