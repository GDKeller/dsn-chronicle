"""Configuration constants for DSN Chronicle."""

import re


# =============================================================================
# API & Paths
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


# =============================================================================
# Display Regex & Constants
# =============================================================================

# Regex to match ANSI escape sequences
ANSI_ESCAPE_RE = re.compile(r'\x1b\[[0-9;]*m')

# Regional indicator symbols (used in flag emoji)
REGIONAL_INDICATOR_START = 0x1F1E6  # 🇦
REGIONAL_INDICATOR_END = 0x1F1FF    # 🇿
