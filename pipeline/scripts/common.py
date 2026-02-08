"""Shared utilities for pipeline tools."""

import json
import os


def load_json(filepath: str, default=None):
    """Load JSON file, return default if not found."""
    if default is None:
        default = {}
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def parse_agencies(agency_str: str) -> list[str]:
    """Parse agency string into list, handling collaborations like 'GSFC/MSU'."""
    if not agency_str:
        return []

    agencies = []
    for part in agency_str.replace('/', ',').replace('  ', ' ').split(','):
        part = part.strip()
        if part:
            agencies.append(part)

    return agencies


def derive_display_name(callsign: str, full_name: str) -> str:
    """
    Derive a short display name from the full name.

    Strategy:
    1. If full name is short (<= 20 chars), use as-is
    2. If callsign appears in parentheses at the end, use that portion
    3. If there's a colon, use text before it
    4. Otherwise, fall back to callsign
    """
    if len(full_name) <= 20:
        return full_name

    # Check for parenthetical abbreviation at end: "Full Name (ABBREV)"
    if "(" in full_name and full_name.endswith(")"):
        paren_start = full_name.rfind("(")
        abbrev = full_name[paren_start + 1:-1]
        if len(abbrev) <= 15 and abbrev.replace("-", "").replace(" ", "").isalnum():
            return abbrev

    # Check for common patterns like "Very Long Name; (ABBREV)"
    if "; (" in full_name:
        parts = full_name.split("; (")
        if len(parts) == 2 and parts[1].endswith(")"):
            return parts[1][:-1]

    # For spacecraft with callsign in the name
    if f"({callsign})" in full_name:
        return callsign

    # Fall back to callsign for very long names
    if len(full_name) > 40:
        return callsign

    return full_name
