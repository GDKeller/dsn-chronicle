#!/usr/bin/env python3
"""
DSN Rate Collector
Collects spacecraft data rates from NASA's Deep Space Network.
Supports both live collection and parsing existing XML archives.
"""

import argparse
import csv
import glob
import json
import os
import re
import signal
import sqlite3
import sys
import time
import urllib.request
import defusedxml.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from random import randint
from typing import Optional

import wcwidth


# =============================================================================
# Configuration
# =============================================================================

API_URL = "https://eyes.nasa.gov/dsn/data/dsn.xml"
DEFAULT_ARCHIVE_DIR = "./xml_archive"
DEFAULT_OUTPUT_DIR = "./data"
DEFAULT_SPACECRAFT_DATA = "./data/spacecraft.json"
DEFAULT_AGENCIES_DATA = "./data/agencies.json"
DEFAULT_COUNTRIES_DATA = "./data/countries.json"
DEFAULT_ANTENNA_DATA = "./data/antennas.json"
DEFAULT_DB_PATH = "./data/dsn_timeseries.db"
POLL_INTERVAL = 5.0  # seconds between API requests


# =============================================================================
# Display Symbols
# =============================================================================

SYMBOLS = {
    # Station/location marker
    "location": "\u25C9",       # ◉ FISHEYE
    # Regular antenna indicators (34m dishes use circles)
    "dish_active": "\u25CF",    # ● BLACK CIRCLE
    "dish_inactive": "\u25CB",  # ○ WHITE CIRCLE
    "dish_idle": "\u25CC",      # ◌ DOTTED CIRCLE (completely idle, not in API)
    # Main antenna indicators (70m dishes use stars, diamond when idle)
    "main_active": "\u2605",    # ★ BLACK STAR
    "main_inactive": "\u2606",  # ☆ WHITE STAR
    "main_idle": "\u25C7",      # ◇ WHITE DIAMOND (not in API)
    # Data direction (filled triangles for visual weight)
    "down": "\u25BC",           # ▼ BLACK DOWN-POINTING TRIANGLE
    "up": "\u25B2",             # ▲ BLACK UP-POINTING TRIANGLE
    # Separators and indicators
    "bullet": "\u2022",         # • BULLET
    "idle": "\u00B7",           # · MIDDLE DOT
}

# Box drawing characters for table display
# Uses LIGHT box drawing characters for a cleaner look
BOX_CHARS = {
    "unicode": {
        "horizontal": "\u2500",      # ─ BOX DRAWINGS LIGHT HORIZONTAL
        "vertical": "\u2502",        # │ BOX DRAWINGS LIGHT VERTICAL
        "cross": "\u253C",           # ┼ BOX DRAWINGS LIGHT VERTICAL AND HORIZONTAL
        "down_t": "\u252C",          # ┬ BOX DRAWINGS LIGHT DOWN AND HORIZONTAL
        "top_left": "\u250C",        # ┌ BOX DRAWINGS LIGHT DOWN AND RIGHT
        "top_right": "\u2510",       # ┐ BOX DRAWINGS LIGHT DOWN AND LEFT
        "up_t": "\u2534",            # ┴ BOX DRAWINGS LIGHT UP AND HORIZONTAL
        "bottom_left": "\u2514",     # └ BOX DRAWINGS LIGHT UP AND RIGHT
        "bottom_right": "\u2518",    # ┘ BOX DRAWINGS LIGHT UP AND LEFT
    },
    "ascii": {
        "horizontal": "-",
        "vertical": "|",
        "cross": "+",
        "down_t": "+",
        "top_left": "+",
        "top_right": "+",
        "up_t": "+",
        "bottom_left": "+",
        "bottom_right": "+",
    },
}

# ANSI color codes
COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "bright_green": "\033[92m",
    "bright_yellow": "\033[93m",
    "bright_cyan": "\033[96m",
}

# Flag data is loaded from JSON files (data/agencies.json, data/countries.json)
# See load_agencies_data() and load_countries_data() functions
_agencies_cache: dict[str, str] = None
_countries_cache: dict[str, dict] = None


# =============================================================================
# Data Classes
# =============================================================================

@dataclass
class SpacecraftRates:
    """Holds collected rate data for all spacecraft."""

    up_rates: dict[str, set[float]] = field(default_factory=dict)
    down_rates: dict[str, set[float]] = field(default_factory=dict)

    def add_rate(self, spacecraft: str, rate: float, direction: str) -> None:
        """Add a rate observation for a spacecraft."""
        if direction == "up":
            if spacecraft not in self.up_rates:
                self.up_rates[spacecraft] = set()
            self.up_rates[spacecraft].add(rate)
        elif direction == "down":
            if spacecraft not in self.down_rates:
                self.down_rates[spacecraft] = set()
            self.down_rates[spacecraft].add(rate)

    def merge(self, other: "SpacecraftRates") -> None:
        """Merge another SpacecraftRates into this one."""
        for spacecraft, rates in other.up_rates.items():
            if spacecraft not in self.up_rates:
                self.up_rates[spacecraft] = set()
            self.up_rates[spacecraft].update(rates)

        for spacecraft, rates in other.down_rates.items():
            if spacecraft not in self.down_rates:
                self.down_rates[spacecraft] = set()
            self.down_rates[spacecraft].update(rates)

    def to_dict(self) -> dict:
        """Convert to JSON-serializable dictionary with callsigns as primary keys."""
        all_spacecraft = sorted(set(self.up_rates.keys()) | set(self.down_rates.keys()))

        spacecraft_data = {}
        for callsign in all_spacecraft:
            spacecraft_data[callsign] = {
                "up_rates": sorted(list(self.up_rates.get(callsign, set()))),
                "down_rates": sorted(list(self.down_rates.get(callsign, set()))),
            }

        return {
            "spacecraft": spacecraft_data,
            "metadata": {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "spacecraft_count": len(all_spacecraft),
                "total_up_observations": sum(len(v) for v in self.up_rates.values()),
                "total_down_observations": sum(len(v) for v in self.down_rates.values()),
            }
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SpacecraftRates":
        """Load from a dictionary (e.g., from JSON)."""
        rates = cls()

        # Handle new format (callsigns as primary keys)
        if "spacecraft" in data:
            for callsign, rate_data in data["spacecraft"].items():
                if rate_data.get("up_rates"):
                    rates.up_rates[callsign] = set(rate_data["up_rates"])
                if rate_data.get("down_rates"):
                    rates.down_rates[callsign] = set(rate_data["down_rates"])
        else:
            # Handle old format for backwards compatibility
            for spacecraft, rate_list in data.get("up_rates", {}).items():
                rates.up_rates[spacecraft] = set(rate_list)
            for spacecraft, rate_list in data.get("down_rates", {}).items():
                rates.down_rates[spacecraft] = set(rate_list)

        return rates


# =============================================================================
# Utility Functions
# =============================================================================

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


def get_spacecraft_flag(spacecraft_id: str, spacecraft_data: dict[str, dict], use_text: bool = False, max_flags: int = 3) -> str:
    """Get flag(s) for a spacecraft based on its agency/agencies.

    Args:
        spacecraft_id: The spacecraft callsign
        spacecraft_data: Dict mapping callsigns to spacecraft info
        use_text: If True, return bracketed country code instead of emoji
        max_flags: Maximum number of flags to display for collaborations

    Returns:
        Flag emoji(s) or bracketed text code(s) like [US][JP] (without trailing space)
    """
    agencies_map = load_agencies_data()
    countries = load_countries_data()
    unknown = countries.get("unknown", {"emoji": "🏳️", "text": "[??]"})

    if spacecraft_id not in spacecraft_data:
        return unknown["text"] if use_text else unknown["emoji"]

    sc_info = spacecraft_data[spacecraft_id]

    # Get agencies list (support both old and new schema)
    agencies_list = sc_info.get("agencies", [])
    if not agencies_list:
        # Fallback to old schema
        agency = sc_info.get("agency", "") or sc_info.get("centerOrAgency", "")
        agencies_list = [agency] if agency else []

    if not agencies_list:
        return unknown["text"] if use_text else unknown["emoji"]

    # Collect unique country codes (preserve order, deduplicate)
    seen_countries = []
    for agency in agencies_list:
        agency_info = agencies_map.get(agency, {})
        country_code = agency_info.get("country", "") if isinstance(agency_info, dict) else agency_info
        if country_code and country_code not in seen_countries:
            seen_countries.append(country_code)

    if not seen_countries:
        return unknown["text"] if use_text else unknown["emoji"]

    # Limit to max_flags and build output
    seen_countries = seen_countries[:max_flags]
    flags = []
    for country_code in seen_countries:
        country_info = countries.get(country_code, unknown)
        flags.append(country_info["text"] if use_text else country_info["emoji"])

    return "".join(flags)


def format_rate(rate: float) -> str:
    """Format a data rate with appropriate units."""
    if rate >= 1_000_000:
        return f"{rate / 1_000_000:.2f} Mb/s"
    elif rate >= 1_000:
        return f"{rate / 1_000:.2f} kb/s"
    else:
        return f"{rate:.2f} b/s"


# Regex to match ANSI escape sequences
ANSI_ESCAPE_RE = re.compile(r'\x1b\[[0-9;]*m')

# Regional indicator symbols (used in flag emoji)
REGIONAL_INDICATOR_START = 0x1F1E6  # 🇦
REGIONAL_INDICATOR_END = 0x1F1FF    # 🇿


def is_flag_emoji_char(char: str) -> bool:
    """Check if character is a regional indicator (flag component)."""
    code = ord(char)
    return REGIONAL_INDICATOR_START <= code <= REGIONAL_INDICATOR_END


def visible_width(text: str) -> int:
    """Calculate the visible terminal width of a string.

    Accounts for:
    - ANSI escape codes (zero width)
    - Wide characters (CJK, emoji) that take 2 columns
    - Combining characters (zero width)
    - Flag emoji (regional indicator pairs) counted as 2 columns
      Note: Terminal.app has rendering quirks with flag emoji. Use --text-flags
      for perfect column alignment in horizontal display mode.
    """
    # Strip ANSI escape codes
    stripped = ANSI_ESCAPE_RE.sub('', text)

    # Calculate width using wcwidth
    width = 0
    i = 0
    chars = list(stripped)
    while i < len(chars):
        char = chars[i]

        # Handle flag emoji (regional indicator pairs)
        # Count as 2 columns - matches wcwidth, avoids blank line rendering bugs
        if is_flag_emoji_char(char) and i + 1 < len(chars) and is_flag_emoji_char(chars[i + 1]):
            width += 2
            i += 2
            continue

        w = wcwidth.wcwidth(char)
        if w >= 0:  # -1 means non-printable
            width += w
        i += 1

    return width


def pad_to_width(text: str, target_width: int) -> str:
    """Pad a string to a target visible width."""
    current_width = visible_width(text)
    if current_width < target_width:
        return text + " " * (target_width - current_width)
    return text


def get_timestamped_filename(base_name: str, extension: str, output_dir: str) -> str:
    """Generate a filename with timestamp to avoid overwrites."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(output_dir, f"{base_name}_{timestamp}.{extension}")


def clear_screen():
    """Clear the terminal screen using ANSI escape codes."""
    # ANSI escape: clear screen and move cursor to home position
    print("\033[2J\033[H", end="", flush=True)


# =============================================================================
# SQLite Database Functions
# =============================================================================

def init_database(db_path: str) -> sqlite3.Connection:
    """Initialize SQLite database and create schema if needed."""
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            spacecraft TEXT NOT NULL,
            direction TEXT NOT NULL CHECK (direction IN ('up', 'down')),
            signal_type TEXT NOT NULL,
            rate_bps REAL NOT NULL,
            UNIQUE(timestamp, spacecraft, direction, signal_type, rate_bps)
        );
        CREATE INDEX IF NOT EXISTS idx_observations_timestamp ON observations(timestamp);
        CREATE INDEX IF NOT EXISTS idx_observations_spacecraft ON observations(spacecraft);
    """)
    conn.commit()
    return conn


def insert_observations(conn: sqlite3.Connection, observations: list["TimeSeriesObservation"]) -> int:
    """Insert observations into database. Returns count of new rows inserted."""
    cursor = conn.cursor()
    inserted = 0
    for obs in observations:
        cursor.execute("""
            INSERT OR IGNORE INTO observations
            (timestamp, spacecraft, direction, signal_type, rate_bps)
            VALUES (?, ?, ?, ?, ?)
        """, (
            obs.timestamp.isoformat(),
            obs.spacecraft,
            obs.direction,
            obs.signal_type,
            obs.rate
        ))
        if cursor.rowcount > 0:
            inserted += 1
    conn.commit()
    return inserted


def get_db_stats(conn: sqlite3.Connection) -> dict:
    """Get database statistics."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM observations")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT timestamp) FROM observations")
    snapshots = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT spacecraft) FROM observations")
    spacecraft = cursor.fetchone()[0]
    return {"total": total, "snapshots": snapshots, "spacecraft": spacecraft}


def get_unique_rates_from_db(conn: sqlite3.Connection) -> SpacecraftRates:
    """Query database to get unique rates per spacecraft."""
    rates = SpacecraftRates()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT spacecraft, direction, rate_bps
        FROM observations
        ORDER BY spacecraft, direction, rate_bps
    """)

    for spacecraft, direction, rate in cursor.fetchall():
        rates.add_rate(spacecraft, rate, direction)

    return rates


def export_timeseries_from_db(conn: sqlite3.Connection, output_path: str) -> int:
    """Export time-series data from database to CSV. Returns row count."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, spacecraft, direction, signal_type, rate_bps
        FROM observations
        ORDER BY timestamp, spacecraft
    """)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    count = 0
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "spacecraft", "direction", "signal_type", "rate_bps"])
        for row in cursor:
            writer.writerow(row)
            count += 1

    return count


# =============================================================================
# XML Parsing
# =============================================================================

@dataclass
class TimeSeriesObservation:
    """A single rate observation with timestamp."""
    timestamp: datetime
    spacecraft: str
    direction: str  # "up" or "down"
    signal_type: str
    rate: float


def extract_data_signals(dish_element, direction: str):
    """
    Extract valid data signals from a dish element.

    Yields (spacecraft, rate) tuples for signals where:
    - spacecraft ID is present
    - dataRate is present and > 0
    - signalType is "data"

    Args:
        dish_element: XML element representing a dish
        direction: "down" for downSignal, "up" for upSignal
    """
    tag = "downSignal" if direction == "down" else "upSignal"
    for signal in dish_element.findall(tag):
        spacecraft = signal.get("spacecraft")
        data_rate = signal.get("dataRate")
        signal_type = signal.get("signalType", "")

        if spacecraft and data_rate and signal_type == "data":
            try:
                rate = float(data_rate)
                if rate > 0:
                    yield spacecraft, rate
            except ValueError:
                continue


def parse_xml_timeseries(content: bytes) -> list[TimeSeriesObservation]:
    """Parse DSN XML and return timestamped observations."""
    observations = []

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return observations

    # Get timestamp
    timestamp_elem = root.find("timestamp")
    if timestamp_elem is None or not timestamp_elem.text:
        return observations

    ts = int(timestamp_elem.text) // 1000
    dt = datetime.fromtimestamp(ts, tz=timezone.utc)

    for child in root:
        if child.tag != "dish":
            continue

        for spacecraft, rate in extract_data_signals(child, "down"):
            observations.append(TimeSeriesObservation(
                timestamp=dt,
                spacecraft=spacecraft,
                direction="down",
                signal_type="data",
                rate=rate
            ))

        for spacecraft, rate in extract_data_signals(child, "up"):
            observations.append(TimeSeriesObservation(
                timestamp=dt,
                spacecraft=spacecraft,
                direction="up",
                signal_type="data",
                rate=rate
            ))

    return observations


def parse_xml_content(content: bytes, debug: bool = False) -> SpacecraftRates:
    """Parse DSN XML content and extract signal rates."""
    rates = SpacecraftRates()

    try:
        root = ET.fromstring(content)
    except ET.ParseError as e:
        print(f"  XML parse error: {e}")
        return rates

    # Iterate same way as display - direct children of root
    for child in root:
        if child.tag != "dish":
            continue

        if debug:
            # Debug mode: verbose logging of all signals
            for signal in child.findall("downSignal"):
                spacecraft = signal.get("spacecraft")
                data_rate = signal.get("dataRate")
                signal_type = signal.get("signalType")
                print(f"  [DEBUG] down: sc={spacecraft}, rate={data_rate}, type={signal_type}")
                if spacecraft and data_rate and signal_type == "data":
                    try:
                        rate = float(data_rate)
                        if rate > 0:
                            rates.add_rate(spacecraft, rate, "down")
                            print(f"  [DEBUG] -> COLLECTED down {spacecraft} {rate}")
                    except ValueError:
                        pass
            for signal in child.findall("upSignal"):
                spacecraft = signal.get("spacecraft")
                data_rate = signal.get("dataRate")
                signal_type = signal.get("signalType")
                print(f"  [DEBUG] up: sc={spacecraft}, rate={data_rate}, type={signal_type}")
                if spacecraft and data_rate and signal_type == "data":
                    try:
                        rate = float(data_rate)
                        if rate > 0:
                            rates.add_rate(spacecraft, rate, "up")
                            print(f"  [DEBUG] -> COLLECTED up {spacecraft} {rate}")
                    except ValueError:
                        pass
        else:
            # Normal mode: use shared helper
            for spacecraft, rate in extract_data_signals(child, "down"):
                rates.add_rate(spacecraft, rate, "down")
            for spacecraft, rate in extract_data_signals(child, "up"):
                rates.add_rate(spacecraft, rate, "up")

    return rates


def parse_xml_file(filepath: str) -> SpacecraftRates:
    """Parse a single XML file."""
    with open(filepath, "rb") as f:
        return parse_xml_content(f.read())


def get_terminal_width() -> int:
    """Get terminal width, with fallback."""
    try:
        import shutil
        return shutil.get_terminal_size().columns
    except Exception:
        return 120


def format_dish_block(
    dish,
    spacecraft_names: dict[str, str],
    max_width: int,
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    antenna_info: dict = None
) -> list[str]:
    """Format a single dish's data as a list of lines.

    Args:
        antenna_info: Optional dict with antenna metadata (size, type, name).
                      If type == "main", uses diamond symbols instead of triangles.
    """
    if spacecraft_data is None:
        spacecraft_data = {}
    lines = []
    c = COLORS if color else {k: "" for k in COLORS}  # Empty strings if no color

    dish_name = dish.attrib.get("name", "Unknown")

    # Check if this is a main antenna (70m dish)
    is_main = antenna_info and antenna_info.get("type") == "main"

    # Check ahead if this dish has any displayable signals
    down_signals = dish.findall("downSignal")
    up_signals = dish.findall("upSignal")

    has_displayable = False
    for signal in down_signals + up_signals:
        signal_type = signal.get("signalType", "")
        data_rate = signal.get("dataRate", "")
        is_data = signal_type == "data"

        if show_all or is_data:
            if data_rate:
                try:
                    if float(data_rate) > 0:
                        has_displayable = True
                        break
                except ValueError:
                    pass

    # Use different symbols for active vs inactive dishes
    # Main antennas (70m) use stars, regular use circles
    if has_displayable:
        symbol = SYMBOLS['main_active'] if is_main else SYMBOLS['dish_active']
        lines.append(f"{c['bright_cyan']}{symbol} Dish: {dish_name}{c['reset']}")
    else:
        symbol = SYMBOLS['main_inactive'] if is_main else SYMBOLS['dish_inactive']
        lines.append(f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}")

    # Collect all signals grouped by spacecraft
    down_signals = dish.findall("downSignal")
    up_signals = dish.findall("upSignal")

    # Get targets
    targets = dish.findall("target")
    target_ids = [t.attrib.get("name", "") for t in targets]

    if not targets and not down_signals and not up_signals:
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")
        return lines

    # Group signals by spacecraft ID
    signals_by_craft = {}

    for signal in down_signals:
        spacecraft_id = signal.get("spacecraft", "")
        if spacecraft_id not in signals_by_craft:
            signals_by_craft[spacecraft_id] = {"down": [], "up": []}
        signals_by_craft[spacecraft_id]["down"].append(signal)

    for signal in up_signals:
        spacecraft_id = signal.get("spacecraft", "")
        if spacecraft_id not in signals_by_craft:
            signals_by_craft[spacecraft_id] = {"down": [], "up": []}
        signals_by_craft[spacecraft_id]["up"].append(signal)

    # Add targets that might not have signals
    for tid in target_ids:
        if tid and tid not in signals_by_craft:
            signals_by_craft[tid] = {"down": [], "up": []}

    if not signals_by_craft:
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")
        return lines

    has_any_data = False

    # Display each spacecraft with its signals
    for spacecraft_id, signals in signals_by_craft.items():
        sc_name = spacecraft_names.get(spacecraft_id, spacecraft_id) if spacecraft_id else "(unknown)"
        flag = get_spacecraft_flag(spacecraft_id, spacecraft_data, text_flags) if spacecraft_id else ""

        # Truncate long names
        display_name = sc_name
        if len(display_name) > max_width - 4:
            display_name = display_name[:max_width - 7] + "..."

        # Add flag before name if available
        if flag:
            display_name = f"{flag} {display_name}"

        craft_lines = []

        # Process down signals for this craft
        for signal in signals["down"]:
            signal_type = signal.get("signalType", "?")
            data_rate = signal.get("dataRate", "")
            is_data = signal_type == "data"

            if is_data:
                has_any_data = True

            if not show_all and not is_data:
                continue

            rate_str = ""
            if data_rate:
                try:
                    rate_val = float(data_rate)
                    rate_str = format_rate(rate_val) if rate_val > 0 else ""
                except ValueError:
                    pass

            # Skip signals without a rate unless show_all
            if not rate_str and not show_all:
                continue

            arrow = f"{c['green']}{SYMBOLS['down']}{c['reset']}"
            if rate_str:
                craft_lines.append(f"    {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
            elif show_all:
                type_tag = f"{c['dim']}[{signal_type[:4]}]{c['reset']}"
                craft_lines.append(f"    {arrow} {type_tag}")

        # Process up signals for this craft
        for signal in signals["up"]:
            signal_type = signal.get("signalType", "?")
            data_rate = signal.get("dataRate", "")
            is_data = signal_type == "data"

            if is_data:
                has_any_data = True

            if not show_all and not is_data:
                continue

            rate_str = ""
            if data_rate:
                try:
                    rate_val = float(data_rate)
                    rate_str = format_rate(rate_val) if rate_val > 0 else ""
                except ValueError:
                    pass

            # Skip signals without a rate unless show_all
            if not rate_str and not show_all:
                continue

            arrow = f"{c['magenta']}{SYMBOLS['up']}{c['reset']}"
            if rate_str:
                craft_lines.append(f"    {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
            elif show_all:
                type_tag = f"{c['dim']}[{signal_type[:4]}]{c['reset']}"
                craft_lines.append(f"    {arrow} {type_tag}")

        # Only show spacecraft if it has signals to display (or show_all)
        if craft_lines or show_all:
            lines.append(f"  {c['white']}{display_name}{c['reset']}")
            lines.extend(craft_lines)
            if not craft_lines:
                idle = SYMBOLS['idle']
                lines.append(f"    {c['dim']}{idle} {idle} {idle}{c['reset']}")

    # If nothing was shown
    if len(lines) == 1:  # Only dish name
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")

    return lines


def format_idle_dish(
    dish_name: str,
    color: bool = False,
    antenna_info: dict = None
) -> list[str]:
    """Format an idle dish (not in API response) as a list of lines."""
    c = COLORS if color else {k: "" for k in COLORS}
    is_main = antenna_info and antenna_info.get("type") == "main"
    # Main antennas use diamond, regular use circle
    symbol = SYMBOLS['main_idle'] if is_main else SYMBOLS['dish_idle']
    idle = SYMBOLS['idle']

    return [
        f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}",
        f"  {c['dim']}{idle} {idle} {idle}{c['reset']}"
    ]


def display_dsn_data_horizontal(
    content: bytes,
    spacecraft_names: dict[str, str],
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    ascii_mode: bool = False,
    short_names: bool = False,
    antenna_data: dict[str, dict] = None
) -> None:
    """Display DSN data with stations side-by-side."""
    if spacecraft_data is None:
        spacecraft_data = {}
    if antenna_data is None:
        antenna_data = {}
    c = COLORS if color else {k: "" for k in COLORS}
    box = BOX_CHARS["ascii"] if ascii_mode else BOX_CHARS["unicode"]

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print("Failed to parse XML")
        return

    # Collect station data from API - build dict of dishes by name for lookup
    api_stations = {}
    current_station = None

    for child in root:
        if child.tag == "station":
            current_station = child.attrib.get("friendlyName", "Unknown")
            api_stations[current_station] = {}
        elif child.tag == "dish" and current_station:
            dish_name = child.attrib.get("name", "Unknown")
            api_stations[current_station][dish_name] = child

    # Use static antenna list if available, otherwise fall back to API stations
    # Canonical station order: Goldstone, Madrid, Canberra
    station_order = ["Goldstone", "Madrid", "Canberra"]
    if antenna_data:
        available = set(antenna_data.keys())
    elif api_stations:
        available = set(api_stations.keys())
    else:
        print("No station data available")
        return
    station_names = [s for s in station_order if s in available]

    # Calculate column widths
    # Separator is " │ " (space + vertical + space = 3 visible chars)
    # Edge verticals with padding: "│ " on left (2 chars), " │" on right (2 chars)
    # Vertical line uses dim color to match the horizontal separator
    sep = f" {c['dim']}{box['vertical']}{c['reset']} "
    edge_left = f"{c['dim']}{box['vertical']}{c['reset']} "
    edge_right = f" {c['dim']}{box['vertical']}{c['reset']}"
    term_width = get_terminal_width()
    num_stations = len(station_names)
    # Account for edge verticals with padding (4 chars total) and column separators (3 chars each)
    available_width = term_width - 4 - (num_stations - 1) * 3
    base_col_width = available_width // num_stations
    remainder = available_width % num_stations
    # Distribute remainder across first N columns (each gets 1 extra char)
    col_widths = [max(base_col_width + (1 if i < remainder else 0), 25) for i in range(num_stations)]

    # Print station headers
    # Station country names
    station_countries = {
        "Goldstone": "USA",
        "Madrid": "Spain",
        "Canberra": "Australia",
    }
    headers = []
    for i, name in enumerate(station_names):
        # Use short names (GDSCC/MDSCC/CDSCC) if flag is set, otherwise full names with country
        if short_names:
            display_name = name.replace("Goldstone", "GDSCC").replace("Canberra", "CDSCC").replace("Madrid", "MDSCC")
        else:
            country = station_countries.get(name, "")
            display_name = f"{name}, {country}" if country else name
        header = f"{c['bold']}{c['cyan']}{display_name}{c['reset']}"
        headers.append(header.center(col_widths[i] + len(c['bold']) + len(c['cyan']) + len(c['reset'])))

    # Top border line with corners and T-junctions
    h = box['horizontal']
    down_t = box['down_t']
    top_left = box['top_left']
    top_right = box['top_right']
    top_junction = h + down_t + h  # ─┬─ (3 chars to match " │ ")
    top_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after corner and before corner to account for edge padding
    top_line = top_left + h + top_junction.join(top_line_parts) + h + top_right
    print(f"{c['dim']}{top_line}{c['reset']}")

    print(f"{edge_left}{sep.join(headers)}{edge_right}")

    # Build separator line with cross intersections where vertical lines pass through
    # The column separator is " │ " (3 chars), so junction must be "─┼─" (3 chars) to align
    h = box['horizontal']
    cross = box['cross']
    # Use T-junctions at the edges where horizontal meets vertical
    left_t = "\u251C" if not ascii_mode else "+"   # ├ BOX DRAWINGS LIGHT VERTICAL AND RIGHT
    right_t = "\u2524" if not ascii_mode else "+"  # ┤ BOX DRAWINGS LIGHT VERTICAL AND LEFT
    junction = h + cross + h  # ─┼─ (3 chars to match " │ ")
    sep_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after left T and before right T to account for edge padding
    sep_line = left_t + h + junction.join(sep_line_parts) + h + right_t
    print(f"{c['dim']}{sep_line}{c['reset']}")

    # Format each station's dishes into columns
    station_columns = []
    for station_idx, name in enumerate(station_names):
        column_lines = []

        # Get antenna list: static list if available, otherwise from API
        # Sort with main antennas first, then by ID for consistent ordering
        if antenna_data and name in antenna_data:
            antenna_ids = get_sorted_antenna_ids(antenna_data[name])
        elif name in api_stations:
            antenna_ids = sorted(api_stations[name].keys())
        else:
            antenna_ids = []

        for i, antenna_id in enumerate(antenna_ids):
            # Get antenna metadata from static data
            antenna_info = antenna_data.get(name, {}).get(antenna_id) if antenna_data else None

            # Check if antenna is in API response
            api_dish = api_stations.get(name, {}).get(antenna_id)

            if api_dish is not None:
                # Antenna is in API - format with signals
                dish_lines = format_dish_block(
                    api_dish, spacecraft_names, col_widths[station_idx],
                    show_all, color, spacecraft_data, text_flags, antenna_info
                )
            else:
                # Antenna not in API - completely idle
                dish_lines = format_idle_dish(antenna_id, color, antenna_info)

            column_lines.extend(dish_lines)
            # Add empty line between dishes (but not after last dish)
            if i < len(antenna_ids) - 1:
                column_lines.append("")
        station_columns.append(column_lines)

    # Find max lines
    max_lines = max(len(col) for col in station_columns) if station_columns else 0

    # Pad columns to same length
    for col in station_columns:
        while len(col) < max_lines:
            col.append("")

    # Print side by side with edge verticals
    for i in range(max_lines):
        row_parts = []
        for col_idx, col in enumerate(station_columns):
            cell = col[i] if i < len(col) else ""
            # Pad to column width (accounting for color codes and emoji width)
            cell = pad_to_width(cell, col_widths[col_idx])
            row_parts.append(cell)
        print(f"{edge_left}{sep.join(row_parts)}{edge_right}")

    # Bottom border line with corners
    bottom_left = box['bottom_left']
    bottom_right = box['bottom_right']
    up_t = box['up_t']
    bottom_junction = h + up_t + h  # ─┴─ (3 chars to match " │ ")
    bottom_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after corner and before corner to account for edge padding
    bottom_line = bottom_left + h + bottom_junction.join(bottom_line_parts) + h + bottom_right
    print(f"{c['dim']}{bottom_line}{c['reset']}")


def display_dsn_data(
    content: bytes,
    spacecraft_names: dict[str, str],
    horizontal: bool = False,
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    ascii_mode: bool = False,
    short_names: bool = False,
    antenna_data: dict[str, dict] = None
) -> None:
    """Display DSN data in human-readable format."""
    if spacecraft_data is None:
        spacecraft_data = {}
    if antenna_data is None:
        antenna_data = {}
    if horizontal:
        # Always use text flags in horizontal mode - emoji flags have rendering
        # bugs in Terminal.app that cause blank lines and alignment issues
        display_dsn_data_horizontal(content, spacecraft_names, show_all, color, spacecraft_data, text_flags=True, ascii_mode=ascii_mode, short_names=short_names, antenna_data=antenna_data)
        return

    c = COLORS if color else {k: "" for k in COLORS}
    box = BOX_CHARS["ascii"] if ascii_mode else BOX_CHARS["unicode"]

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print("Failed to parse XML")
        return

    line_char = box["horizontal"]
    current_station_name = None
    for child in root:
        if child.tag == "station":
            current_station_name = child.attrib.get('friendlyName', 'Unknown')
            print()
            print(f"{c['dim']}{line_char * 50}{c['reset']}")
            print(f"{c['bold']}{c['cyan']}{SYMBOLS['location']} STATION: {current_station_name}{c['reset']}")
            print(f"{c['dim']}{line_char * 50}{c['reset']}")

        elif child.tag == "dish":
            print()

            # Collect signals grouped by spacecraft
            down_signals = child.findall("downSignal")
            up_signals = child.findall("upSignal")
            targets = child.findall("target")
            target_ids = [t.attrib.get("name", "") for t in targets]

            # Check ahead if this dish has any displayable signals
            has_displayable = False
            for signal in down_signals + up_signals:
                signal_type = signal.get("signalType", "")
                data_rate = signal.get("dataRate", "")
                is_data = signal_type == "data"

                if show_all or is_data:
                    if data_rate:
                        try:
                            if float(data_rate) > 0:
                                has_displayable = True
                                break
                        except ValueError:
                            pass

            # Dim dish name if no displayable signals
            dish_name = child.attrib.get('name', 'Unknown')
            # Check if this is a main antenna
            antenna_info = antenna_data.get(current_station_name, {}).get(dish_name) if current_station_name else None
            is_main = antenna_info and antenna_info.get("type") == "main"
            # Main antennas use stars, regular use circles
            if has_displayable:
                symbol = SYMBOLS['main_active'] if is_main else SYMBOLS['dish_active']
                print(f"{c['bright_cyan']}{symbol} Dish: {dish_name}{c['reset']}")
            else:
                symbol = SYMBOLS['main_inactive'] if is_main else SYMBOLS['dish_inactive']
                print(f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}")

            if not targets and not down_signals and not up_signals:
                idle = SYMBOLS['idle']
                print(f"   {c['dim']}{idle} {idle} {idle}{c['reset']}")
                continue

            # Group signals by spacecraft ID
            signals_by_craft = {}

            for signal in down_signals:
                spacecraft_id = signal.get("spacecraft", "")
                if spacecraft_id not in signals_by_craft:
                    signals_by_craft[spacecraft_id] = {"down": [], "up": []}
                signals_by_craft[spacecraft_id]["down"].append(signal)

            for signal in up_signals:
                spacecraft_id = signal.get("spacecraft", "")
                if spacecraft_id not in signals_by_craft:
                    signals_by_craft[spacecraft_id] = {"down": [], "up": []}
                signals_by_craft[spacecraft_id]["up"].append(signal)

            # Add targets that might not have signals
            for tid in target_ids:
                if tid and tid not in signals_by_craft:
                    signals_by_craft[tid] = {"down": [], "up": []}

            if not signals_by_craft:
                print(f"   {c['dim']}(no target){c['reset']}")
                continue

            has_any_data = False
            shown_any = False

            # Display each spacecraft with its signals
            for spacecraft_id, signals in signals_by_craft.items():
                sc_name = spacecraft_names.get(spacecraft_id, spacecraft_id) if spacecraft_id else "(unknown)"
                flag = get_spacecraft_flag(spacecraft_id, spacecraft_data, text_flags) if spacecraft_id else ""
                display_name = f"{flag} {sc_name}" if flag else sc_name
                craft_output = []

                # Process down signals
                for signal in signals["down"]:
                    signal_type = signal.get("signalType", "?")
                    data_rate = signal.get("dataRate", "")
                    is_data = signal_type == "data"

                    if is_data:
                        has_any_data = True

                    if not show_all and not is_data:
                        continue

                    rate_str = ""
                    if data_rate:
                        try:
                            rate_val = float(data_rate)
                            rate_str = format_rate(rate_val) if rate_val > 0 else ""
                        except ValueError:
                            pass

                    # Skip signals without a rate unless show_all
                    if not rate_str and not show_all:
                        continue

                    arrow = f"{c['green']}{SYMBOLS['down']}{c['reset']}"
                    if rate_str:
                        craft_output.append(f"      {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
                    elif show_all:
                        type_tag = f"{c['dim']}[{signal_type}]{c['reset']}"
                        craft_output.append(f"      {arrow} {type_tag}")

                # Process up signals
                for signal in signals["up"]:
                    signal_type = signal.get("signalType", "?")
                    data_rate = signal.get("dataRate", "")
                    is_data = signal_type == "data"

                    if is_data:
                        has_any_data = True

                    if not show_all and not is_data:
                        continue

                    rate_str = ""
                    if data_rate:
                        try:
                            rate_val = float(data_rate)
                            rate_str = format_rate(rate_val) if rate_val > 0 else ""
                        except ValueError:
                            pass

                    # Skip signals without a rate unless show_all
                    if not rate_str and not show_all:
                        continue

                    arrow = f"{c['magenta']}{SYMBOLS['up']}{c['reset']}"
                    if rate_str:
                        craft_output.append(f"      {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
                    elif show_all:
                        type_tag = f"{c['dim']}[{signal_type}]{c['reset']}"
                        craft_output.append(f"      {arrow} {type_tag}")

                # Only show spacecraft if it has signals to display
                if craft_output or show_all:
                    print(f"   {c['white']}{display_name}{c['reset']}")
                    for line in craft_output:
                        print(line)
                    if not craft_output:
                        print(f"      {c['dim']}(no signals){c['reset']}")
                    shown_any = True

            if not shown_any:
                if not show_all and not has_any_data:
                    print(f"   {c['dim']}(no data signals){c['reset']}")
                else:
                    print(f"   {c['dim']}(no signals){c['reset']}")

            print(f"   {c['dim']}{'-' * 40}{c['reset']}")


# =============================================================================
# =============================================================================
# Live Collection
# =============================================================================

def fetch_dsn_data(quiet: bool = False) -> Optional[bytes]:
    """Fetch current DSN data from NASA API."""
    cache_buster = randint(1000000000, 9999999999)
    url = f"{API_URL}?r={cache_buster}"

    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read()
    except Exception as e:
        if not quiet:
            print(f"Fetch error: {e}")
        return None


def collect_live(
    duration_minutes: Optional[int],
    archive_dir: Optional[str],
    spacecraft_names: dict[str, str],
    quiet: bool = False,
    horizontal: bool = False,
    debug: bool = False,
    show_all: bool = False,
    color: bool = False,
    db_conn: sqlite3.Connection = None,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    ascii_mode: bool = False,
    utc_time: bool = False,
    short_names: bool = False,
    antenna_data: dict[str, dict] = None,
    poll_interval: int = int(POLL_INTERVAL)
) -> None:
    """
    Collect live DSN data to SQLite database.

    Args:
        duration_minutes: Duration in minutes, or None for infinite (until Ctrl+C)
        archive_dir: Directory to save XML files, or None to skip archiving
        spacecraft_names: Mapping of spacecraft IDs to names
        quiet: If True, skip real-time display
        horizontal: If True, display stations side-by-side
        debug: If True, show debug info about signals
        show_all: If True, show all signal types (not just data)
        color: If True, enable colorized output
        db_conn: SQLite connection for storing observations
        spacecraft_data: Full spacecraft metadata including agency info for flags
        text_flags: If True, use text country codes instead of emoji flags
        ascii_mode: If True, use ASCII characters for table borders
        utc_time: If True, display timestamps in UTC (default: local time)
    """
    if spacecraft_data is None:
        spacecraft_data = {}
    if duration_minutes:
        print(f"Collecting for {duration_minutes} minutes...")
    else:
        print("Collecting indefinitely (Ctrl+C to stop)...")

    print(f"Polling every {poll_interval} seconds")

    if archive_dir:
        os.makedirs(archive_dir, exist_ok=True)
        print(f"Archiving XML to: {archive_dir}")

    print()

    start_time = time.time()
    end_time = start_time + (duration_minutes * 60) if duration_minutes else None
    request_count = 0
    consecutive_failures = 0
    running = True

    def handle_interrupt(signum, frame):
        nonlocal running
        print("\n\nStopping collection...")
        running = False

    # Set up Ctrl+C handler
    original_handler = signal.signal(signal.SIGINT, handle_interrupt)

    try:
        while running:
            if end_time and time.time() >= end_time:
                break

            loop_start = time.time()
            request_count += 1

            content = fetch_dsn_data(quiet=quiet)

            if content:
                consecutive_failures = 0  # Reset on success

                # Parse and store observations
                observations = parse_xml_timeseries(content)
                insert_observations(db_conn, observations)

                # Display real-time data (non-quiet mode)
                if not quiet:
                    clear_screen()
                    bull = SYMBOLS['bullet']
                    term_width = get_terminal_width()
                    # Padding to align header with table content (1 space on each side)
                    pad = " "
                    content_width = term_width - 2  # Account for left/right padding

                    # Parse timestamp from content
                    time_str = ""
                    try:
                        xml_root = ET.fromstring(content)
                        ts_elem = xml_root.find("timestamp")
                        if ts_elem is not None and ts_elem.text:
                            ts = int(ts_elem.text) // 1000
                            if utc_time:
                                # UTC: 24-hour format with UTC label
                                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
                                time_str = dt.strftime('%b %d %H:%M:%S') + ' UTC'
                            else:
                                # Local: 12-hour format with am/pm
                                dt = datetime.fromtimestamp(ts).astimezone()  # Local timezone
                                time_str = dt.strftime('%b %d %-I:%M:%S%p %Z').replace('AM', 'am').replace('PM', 'pm')
                    except ET.ParseError:
                        pass

                    # Get stats
                    stats = get_db_stats(db_conn)
                    total_known = len(spacecraft_data) if spacecraft_data else 0

                    # Build TUI header: Title left, stats center, time right
                    title = "DSN Rate Collector"
                    if total_known > 0:
                        stats_str = f"{stats['spacecraft']}/{total_known} spacecraft seen {bull} {stats['snapshots']:,} snapshots"
                    else:
                        stats_str = f"{stats['spacecraft']} spacecraft seen {bull} {stats['snapshots']:,} snapshots"

                    # Calculate padding for centered stats
                    title_len = len(title)
                    time_len = len(time_str)
                    stats_len = len(stats_str)

                    # Single-line header if it fits
                    total_content = title_len + stats_len + time_len + 4  # 4 for spacing
                    if total_content <= content_width:
                        # Distribute space evenly
                        left_pad = (content_width - stats_len) // 2 - title_len
                        right_pad = content_width - title_len - left_pad - stats_len - time_len
                        print(f"{pad}{title}{' ' * max(left_pad, 2)}{stats_str}{' ' * max(right_pad, 2)}{time_str}{pad}")
                    else:
                        # Two lines if too narrow
                        print(f"{pad}{title}{' ' * (content_width - title_len - time_len)}{time_str}{pad}")
                        print(f"{pad}{stats_str.center(content_width)}{pad}")

                    # Status line (dimmer): Ctrl+C left, request center, poll right
                    status_left = "Ctrl+C stop"
                    status_center_parts = [f"Request #{request_count}"]
                    if end_time:
                        remaining = int((end_time - time.time()) / 60)
                        status_center_parts.append(f"~{remaining}m left")
                    if archive_dir:
                        status_center_parts.append("archiving")
                    status_center = f" {bull} ".join(status_center_parts)
                    status_right = f"Updating every {poll_interval}s"

                    center_left_pad = (content_width - len(status_center)) // 2 - len(status_left)
                    center_right_pad = content_width - len(status_left) - max(center_left_pad, 2) - len(status_center) - len(status_right)
                    print(f"{pad}\033[2m{status_left}{' ' * max(center_left_pad, 2)}{status_center}{' ' * max(center_right_pad, 2)}{status_right}\033[0m")

                    print()
                    display_dsn_data(content, spacecraft_names, horizontal, show_all, color, spacecraft_data, text_flags, ascii_mode, short_names, antenna_data)

                # Archive XML
                if archive_dir:
                    try:
                        root = ET.fromstring(content)
                        timestamp = root.find("timestamp")
                        if timestamp is not None and timestamp.text:
                            ts = int(timestamp.text) // 1000
                            filepath = os.path.join(archive_dir, f"dsn_{ts}.xml")
                            if not os.path.exists(filepath):
                                with open(filepath, "wb") as f:
                                    f.write(content)
                    except Exception:
                        pass

                # Quiet mode: compact progress line
                if quiet:
                    elapsed = int(time.time() - start_time)
                    elapsed_str = f"{elapsed // 60}m {elapsed % 60}s"
                    stats = get_db_stats(db_conn)
                    progress = f"\rCollecting... {elapsed_str} | Requests: {request_count} | Snapshots: {stats['snapshots']} | Spacecraft: {stats['spacecraft']} | DB rows: {stats['total']}"
                    print(progress, end="", flush=True)

            else:
                # Fetch failed
                consecutive_failures += 1
                if not quiet:
                    print(f"Fetch failed, retrying... (attempt {consecutive_failures})")
                else:
                    elapsed = int(time.time() - start_time)
                    elapsed_str = f"{elapsed // 60}m {elapsed % 60}s"
                    stats = get_db_stats(db_conn)
                    # Show status with failure count, staying on same line
                    progress = f"\r[!] Offline {elapsed_str} | {consecutive_failures} failures | Last good: {stats['snapshots']} snapshots, {stats['total']} rows"
                    print(progress.ljust(100), end="", flush=True)

            # Wait for next poll interval
            if running:
                elapsed = time.time() - loop_start
                sleep_time = max(0, poll_interval - elapsed)

                if end_time:
                    sleep_time = min(sleep_time, max(0, end_time - time.time()))

                if sleep_time > 0:
                    time.sleep(sleep_time)

    finally:
        signal.signal(signal.SIGINT, original_handler)

    if quiet:
        print()  # New line after progress

    print(f"\nCollection complete. Made {request_count} requests.")


# =============================================================================
# Output Generation
# =============================================================================

def save_timeseries_csv(observations: list[TimeSeriesObservation], output_path: str) -> None:
    """Save time-series observations to CSV file."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "spacecraft", "direction", "signal_type", "rate_bps"])

        for obs in observations:
            writer.writerow([
                obs.timestamp.isoformat(),
                obs.spacecraft,
                obs.direction,
                obs.signal_type,
                obs.rate
            ])

    print(f"Saved time-series CSV: {output_path} ({len(observations)} observations)")


def save_json(rates: SpacecraftRates, output_path: str) -> None:
    """Save rates to JSON file."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(rates.to_dict(), f, indent=2)

    print(f"Saved JSON: {output_path}")


def generate_cpp_header(rates: SpacecraftRates, output_path: str) -> None:
    """Generate C++ header file with rate constants."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    all_spacecraft = sorted(set(rates.up_rates.keys()) | set(rates.down_rates.keys()))

    lines = [
        "// Auto-generated spacecraft rate data",
        f"// Generated: {datetime.now(timezone.utc).isoformat()}",
        "// Source: NASA Deep Space Network",
        "",
        "#pragma once",
        "",
        "#include <map>",
        "#include <string>",
        "#include <vector>",
        "",
        "namespace DSNRates {",
        "",
        "struct SpacecraftRate {",
        "    std::vector<float> upRates;",
        "    std::vector<float> downRates;",
        "};",
        "",
        "inline std::map<std::string, SpacecraftRate> getPlaceholderRates() {",
        "    return {",
    ]

    for i, spacecraft in enumerate(all_spacecraft):
        up = sorted(rates.up_rates.get(spacecraft, set()))
        down = sorted(rates.down_rates.get(spacecraft, set()))

        # Format rate arrays (limit to reasonable size for header)
        up_str = ", ".join(f"{r:.1f}f" for r in up[:20])
        down_str = ", ".join(f"{r:.1f}f" for r in down[:20])

        comma = "," if i < len(all_spacecraft) - 1 else ""
        lines.append(f'        {{"{spacecraft}", {{{{{up_str}}}, {{{down_str}}}}}}}{comma}')

    lines.extend([
        "    };",
        "}",
        "",
        "}  // namespace DSNRates",
        "",
    ])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Saved C++ header: {output_path}")


# =============================================================================
# CLI
# =============================================================================

def cmd_live(args, spacecraft_names: dict[str, str], spacecraft_data: dict[str, dict] = None, antenna_data: dict[str, dict] = None) -> None:
    """Handle the 'live' subcommand."""
    if spacecraft_data is None:
        spacecraft_data = {}
    if antenna_data is None:
        antenna_data = {}
    archive_dir = args.archive_dir if args.save_xml else None

    poll_interval = args.interval

    # Always use SQLite
    db_conn = init_database(args.db)

    if args.quiet:
        print("=" * 60)
        print("DSN Rate Collector - Live Mode")
        print("=" * 60)
        print()
    print(f"Database: {args.db}")

    try:
        collect_live(
            duration_minutes=args.duration,
            archive_dir=archive_dir,
            spacecraft_names=spacecraft_names,
            quiet=args.quiet,
            horizontal=args.horizontal,
            debug=args.debug,
            show_all=args.all_signals,
            color=args.color,
            db_conn=db_conn,
            spacecraft_data=spacecraft_data,
            text_flags=args.text_flags,
            ascii_mode=args.ascii,
            utc_time=args.utc,
            short_names=args.short_names,
            antenna_data=antenna_data,
            poll_interval=poll_interval
        )
    finally:
        db_conn.close()

    # Show final stats
    db_conn = sqlite3.connect(args.db)
    stats = get_db_stats(db_conn)
    print()
    print("=" * 60)
    print("Collection Summary")
    print("=" * 60)
    print(f"Total observations: {stats['total']:,}")
    print(f"Unique snapshots:   {stats['snapshots']:,}")
    print(f"Unique spacecraft:  {stats['spacecraft']}")
    db_conn.close()


def cmd_export_rates(args) -> None:
    """Handle the 'export-rates' subcommand - derive unique rates from DB."""
    if not os.path.exists(args.db):
        print(f"Error: Database not found: {args.db}")
        sys.exit(1)

    print("=" * 60)
    print("DSN Rate Collector - Export Rates")
    print("=" * 60)
    print()
    print(f"Database: {args.db}")

    conn = sqlite3.connect(args.db)
    rates = get_unique_rates_from_db(conn)

    # Summary
    all_spacecraft = set(rates.up_rates.keys()) | set(rates.down_rates.keys())
    print(f"Spacecraft: {len(all_spacecraft)}")
    print(f"Unique uplink rates: {sum(len(v) for v in rates.up_rates.values())}")
    print(f"Unique downlink rates: {sum(len(v) for v in rates.down_rates.values())}")
    print()

    # Generate output files
    os.makedirs(args.output_dir, exist_ok=True)
    json_path = os.path.join(args.output_dir, "spacecraft_rates.json")
    save_json(rates, json_path)

    if not args.no_header:
        header_path = os.path.join(args.output_dir, "spacecraft_rates.h")
        generate_cpp_header(rates, header_path)

    conn.close()
    print("\nDone!")


def cmd_export_csv(args) -> None:
    """Handle the 'export-csv' subcommand - export time-series to CSV."""
    if not os.path.exists(args.db):
        print(f"Error: Database not found: {args.db}")
        sys.exit(1)

    print("=" * 60)
    print("DSN Rate Collector - Export CSV")
    print("=" * 60)
    print()
    print(f"Database: {args.db}")

    conn = sqlite3.connect(args.db)

    os.makedirs(args.output_dir, exist_ok=True)
    csv_path = get_timestamped_filename("timeseries", "csv", args.output_dir)

    count = export_timeseries_from_db(conn, csv_path)
    print(f"Exported {count:,} observations to: {csv_path}")

    conn.close()
    print("\nDone!")


def cmd_archive(args) -> None:
    """Handle the 'archive' subcommand - process existing XML files into DB."""
    print("=" * 60)
    print("DSN Rate Collector - Archive Import")
    print("=" * 60)
    print()

    db_conn = init_database(args.db)
    print(f"Database: {args.db}")

    xml_files = sorted(glob.glob(os.path.join(args.dir, "*.xml")))
    total_files = len(xml_files)

    if total_files == 0:
        print(f"No XML files found in {args.dir}")
        db_conn.close()
        return

    if args.limit:
        xml_files = xml_files[:args.limit]
        print(f"Processing {args.limit} of {total_files} XML files...")
    else:
        print(f"Processing {total_files} XML files...")

    total_inserted = 0
    for i, filepath in enumerate(xml_files, 1):
        with open(filepath, "rb") as f:
            content = f.read()
        observations = parse_xml_timeseries(content)
        inserted = insert_observations(db_conn, observations)
        total_inserted += inserted

        if i % 1000 == 0 or i == len(xml_files):
            stats = get_db_stats(db_conn)
            print(f"  [{i}/{len(xml_files)}] {stats['spacecraft']} spacecraft, "
                  f"{stats['snapshots']} snapshots, {stats['total']} total obs")

    db_conn.close()

    print()
    print(f"Imported {total_inserted:,} new observations")
    print("\nDone!")


def main():
    parser = argparse.ArgumentParser(
        description="Collect spacecraft data rates from NASA Deep Space Network",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s live                           # Collect to SQLite (Ctrl+C to stop)
  %(prog)s live -q                        # Quiet mode (progress only)
  %(prog)s live --duration 60             # Collect for 60 minutes
  %(prog)s live -i 10                     # Poll every 10 seconds
  %(prog)s live -H -c                     # Horizontal display + color
  %(prog)s live --save-xml                # Also archive raw XML files

  %(prog)s export-rates                   # Generate JSON/C++ from collected data
  %(prog)s export-csv                     # Export time-series to CSV

  %(prog)s archive                        # Import existing XML archive to DB
  %(prog)s archive --limit 1000           # Import first 1000 XML files
        """
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Live subcommand
    live_parser = subparsers.add_parser("live", help="Collect live DSN data to SQLite")
    live_parser.add_argument(
        "--duration", "-t",
        type=int,
        default=None,
        help="Collection duration in minutes (omit for infinite)"
    )
    live_parser.add_argument(
        "--db",
        default=DEFAULT_DB_PATH,
        help=f"SQLite database path (default: {DEFAULT_DB_PATH})"
    )
    live_parser.add_argument(
        "--save-xml",
        action="store_true",
        help="Also save raw XML files to archive"
    )
    live_parser.add_argument(
        "--archive-dir",
        default=DEFAULT_ARCHIVE_DIR,
        help=f"Directory for XML archive (default: {DEFAULT_ARCHIVE_DIR})"
    )
    live_parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Skip real-time display, show progress only"
    )
    live_parser.add_argument(
        "--horizontal", "-H",
        action="store_true",
        help="Display stations side-by-side (requires wide terminal)"
    )
    live_parser.add_argument(
        "--debug",
        action="store_true",
        help="Show debug info about signals being parsed"
    )
    live_parser.add_argument(
        "--all-signals", "-a",
        action="store_true",
        help="Show all signal types (default: only data signals)"
    )
    live_parser.add_argument(
        "--color", "-c",
        action="store_true",
        help="Enable colorized output"
    )
    live_parser.add_argument(
        "--spacecraft-data",
        default=DEFAULT_SPACECRAFT_DATA,
        help=f"Spacecraft metadata JSON file (default: {DEFAULT_SPACECRAFT_DATA})"
    )
    live_parser.add_argument(
        "--text-flags",
        action="store_true",
        help="Use text country codes (US, EU, JP) instead of emoji flags"
    )
    live_parser.add_argument(
        "--ascii",
        action="store_true",
        help="Use ASCII characters for table borders (for limited terminals)"
    )
    live_parser.add_argument(
        "--utc",
        action="store_true",
        help="Display timestamps in UTC (default: local time)"
    )
    live_parser.add_argument(
        "--short-names",
        action="store_true",
        help="Use short station names (GDSCC, MDSCC, CDSCC) instead of full names"
    )
    def poll_interval_type(value: str) -> int:
        """Parse and validate poll interval argument."""
        # Check if user tried to use a float
        if '.' in value:
            raise argparse.ArgumentTypeError(
                f"'{value}' is not valid - only whole seconds are accepted (e.g., 5, 10, 30)"
            )
        try:
            interval = int(value)
        except ValueError:
            raise argparse.ArgumentTypeError(
                f"'{value}' is not a valid integer"
            )
        if interval < 1:
            raise argparse.ArgumentTypeError(
                f"interval must be at least 1 second (got {interval})"
            )
        return interval

    live_parser.add_argument(
        "--interval", "-i",
        type=poll_interval_type,
        default=int(POLL_INTERVAL),
        help=f"Poll interval in whole seconds (default: {int(POLL_INTERVAL)}, minimum: 1)"
    )

    # Export rates subcommand
    export_rates_parser = subparsers.add_parser(
        "export-rates",
        help="Export unique rates from DB to JSON/C++ header"
    )
    export_rates_parser.add_argument(
        "--db",
        default=DEFAULT_DB_PATH,
        help=f"SQLite database path (default: {DEFAULT_DB_PATH})"
    )
    export_rates_parser.add_argument(
        "--output-dir", "-o",
        default=DEFAULT_OUTPUT_DIR,
        help=f"Output directory (default: {DEFAULT_OUTPUT_DIR})"
    )
    export_rates_parser.add_argument(
        "--no-header",
        action="store_true",
        help="Skip C++ header generation"
    )

    # Export CSV subcommand
    export_csv_parser = subparsers.add_parser(
        "export-csv",
        help="Export time-series from DB to CSV"
    )
    export_csv_parser.add_argument(
        "--db",
        default=DEFAULT_DB_PATH,
        help=f"SQLite database path (default: {DEFAULT_DB_PATH})"
    )
    export_csv_parser.add_argument(
        "--output-dir", "-o",
        default=DEFAULT_OUTPUT_DIR,
        help=f"Output directory (default: {DEFAULT_OUTPUT_DIR})"
    )

    # Archive subcommand
    archive_parser = subparsers.add_parser(
        "archive",
        help="Import existing XML archive into database"
    )
    archive_parser.add_argument(
        "--dir", "-d",
        default=DEFAULT_ARCHIVE_DIR,
        help=f"Archive directory (default: {DEFAULT_ARCHIVE_DIR})"
    )
    archive_parser.add_argument(
        "--db",
        default=DEFAULT_DB_PATH,
        help=f"SQLite database path (default: {DEFAULT_DB_PATH})"
    )
    archive_parser.add_argument(
        "--limit", "-l",
        type=int,
        help="Limit number of files to process"
    )

    args = parser.parse_args()

    # Dispatch to command handlers
    if args.command == "live":
        spacecraft_data = load_spacecraft_data(args.spacecraft_data)
        spacecraft_names = load_spacecraft_names(args.spacecraft_data)
        antenna_data = load_antenna_data()
        cmd_live(args, spacecraft_names, spacecraft_data, antenna_data)
    elif args.command == "export-rates":
        cmd_export_rates(args)
    elif args.command == "export-csv":
        cmd_export_csv(args)
    elif args.command == "archive":
        cmd_archive(args)


if __name__ == "__main__":
    main()
