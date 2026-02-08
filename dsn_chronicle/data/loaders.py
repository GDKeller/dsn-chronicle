"""Data loading functions for DSN Chronicle."""

import json
import os

from dsn_chronicle.core.config import (
    DEFAULT_AGENCIES_DATA,
    DEFAULT_COUNTRIES_DATA,
    DEFAULT_ANTENNA_DATA,
)

# Lazy-loaded caches
_agencies_cache: dict[str, str] = None
_countries_cache: dict[str, dict] = None


def load_spacecraft_data(filepath: str) -> dict[str, dict]:
    """Load full spacecraft metadata including agency info."""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_spacecraft_names(filepath: str) -> dict[str, str]:
    """Load spacecraft ID to displayName mapping from spacecraft.json."""
    data = load_spacecraft_data(filepath)
    names = {}
    for callsign, info in data.items():
        if isinstance(info, dict):
            # New schema: use displayName field
            names[callsign] = info.get("displayName", info.get("fullName", callsign))
        else:
            # Legacy format: value is the name directly
            names[callsign] = info
    return names


def load_agencies_data(filepath: str = DEFAULT_AGENCIES_DATA) -> dict[str, dict]:
    """Load agency data (name and country code)."""
    global _agencies_cache
    if _agencies_cache is not None:
        return _agencies_cache
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            _agencies_cache = json.load(f)
            return _agencies_cache
    return {}


def load_countries_data(filepath: str = DEFAULT_COUNTRIES_DATA) -> dict[str, dict]:
    """Load country code to display info mapping."""
    global _countries_cache
    if _countries_cache is not None:
        return _countries_cache
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            _countries_cache = json.load(f)
            return _countries_cache
    return {}


def load_antenna_data(filepath: str = DEFAULT_ANTENNA_DATA) -> dict[str, dict]:
    """Load antenna reference data (station -> antenna -> metadata)."""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def get_sorted_antenna_ids(station_antennas: dict[str, dict]) -> list[str]:
    """Get antenna IDs sorted with main antennas first, then by ID.

    Args:
        station_antennas: Dict of antenna_id -> antenna_info for a station

    Returns:
        List of antenna IDs sorted: main first, then alphabetically by ID
    """
    def sort_key(antenna_id: str) -> tuple:
        info = station_antennas.get(antenna_id, {})
        is_main = info.get("type") == "main"
        # Main antennas sort first (0), others second (1), then by ID
        return (0 if is_main else 1, antenna_id)

    return sorted(station_antennas.keys(), key=sort_key)
