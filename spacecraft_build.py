#!/usr/bin/env python3
"""
Build spacecraft.json from archive extraction or existing spacecraft data.

This script transforms spacecraft data into the canonical format used by
the application, with proper separation of fullName, displayName, and agency.
"""

import argparse
import json
import os
import sys
from pathlib import Path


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


def load_json(filepath: str) -> dict:
    """Load JSON file, return empty dict if not found."""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def build_from_existing(
    spacecraft_path: str,
    display_overrides_path: str = None,
    output_path: str = None
) -> dict:
    """
    Build spacecraft.json from existing spacecraft.json (old format).

    Args:
        spacecraft_path: Path to existing spacecraft.json with old schema
        display_overrides_path: Optional path to displayNames.json overrides
        output_path: Path to write the new spacecraft.json

    Returns:
        Dict of spacecraft data in new schema
    """
    existing = load_json(spacecraft_path)
    overrides = load_json(display_overrides_path) if display_overrides_path else {}

    spacecraft = {}

    for callsign, data in existing.items():
        if isinstance(data, dict):
            full_name = data.get("friendlyName", callsign)
            agency_str = data.get("centerOrAgency", "")
        else:
            # Handle simple string format (old spacecraftNames.json style)
            full_name = data
            agency_str = ""

        # Use override displayName if available, otherwise derive from fullName
        if callsign in overrides:
            display_name = overrides[callsign]
        else:
            display_name = derive_display_name(callsign, full_name)

        spacecraft[callsign] = {
            "fullName": full_name,
            "displayName": display_name,
            "agencies": parse_agencies(agency_str)
        }

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(spacecraft, f, indent=2, ensure_ascii=False)
        print(f"Built {len(spacecraft)} spacecraft entries -> {output_path}")

    return spacecraft


def derive_display_name(callsign: str, full_name: str) -> str:
    """
    Derive a short display name from the full name.

    Strategy:
    1. If full name is short (<= 20 chars), use as-is
    2. If callsign appears in parentheses at the end, use that portion
    3. If there's a colon, use text before it
    4. Otherwise, fall back to callsign
    """
    # Short names don't need abbreviation
    if len(full_name) <= 20:
        return full_name

    # Check for parenthetical abbreviation at end: "Full Name (ABBREV)"
    if "(" in full_name and full_name.endswith(")"):
        # Extract what's in the last parentheses
        paren_start = full_name.rfind("(")
        abbrev = full_name[paren_start + 1:-1]
        # If it's a reasonable abbreviation (short, alphanumeric)
        if len(abbrev) <= 15 and abbrev.replace("-", "").replace(" ", "").isalnum():
            return abbrev

    # Check for common patterns like "Very Long Name; (ABBREV)"
    if "; (" in full_name:
        parts = full_name.split("; (")
        if len(parts) == 2 and parts[1].endswith(")"):
            return parts[1][:-1]

    # For spacecraft with callsign in the name, try to extract meaningful part
    # e.g., "Mars Reconnaissance Orbiter (MRO)" -> "MRO"
    if f"({callsign})" in full_name:
        return callsign

    # Fall back to callsign for very long names
    if len(full_name) > 40:
        return callsign

    return full_name


def build_from_archive(
    archive_path: str,
    output_path: str = None,
    display_overrides_path: str = None
) -> dict:
    """
    Build spacecraft.json from archive JSON (PDF extraction).

    Args:
        archive_path: Path to archive/mission_*.json file
        output_path: Path to write the new spacecraft.json
        display_overrides_path: Optional path to displayNames.json overrides

    Returns:
        Dict of spacecraft data in new schema
    """
    archive = load_json(archive_path)
    overrides = load_json(display_overrides_path) if display_overrides_path else {}

    spacecraft = {}

    # Archive format varies - handle both list and dict formats
    if isinstance(archive, list):
        entries = archive
    elif isinstance(archive, dict):
        # If dict, values should be the entries
        entries = list(archive.values()) if archive else []
    else:
        entries = []

    for entry in entries:
        if not isinstance(entry, dict):
            continue

        # Handle multiple field naming conventions from different extraction tools
        callsign = (
            entry.get("acronym", "") or
            entry.get("abbrev", "") or
            entry.get("callsign", "")
        )
        if not callsign:
            continue

        # Get full name - clean up newlines from PDF extraction
        full_name = (
            entry.get("mission_name", "") or
            entry.get("friendlyName", "") or
            entry.get("fullName", callsign)
        )
        # Clean up newlines that appear in PDF extractions
        full_name = full_name.replace("\n", " ").strip()

        # Get agency
        agency = (
            entry.get("center_agency", "") or
            entry.get("centerOrAgency", "") or
            entry.get("agency", "")
        )

        # Use override displayName if available
        if callsign in overrides:
            display_name = overrides[callsign]
        else:
            display_name = derive_display_name(callsign, full_name)

        spacecraft[callsign] = {
            "fullName": full_name,
            "displayName": display_name,
            "agencies": parse_agencies(agency)
        }

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(spacecraft, f, indent=2, ensure_ascii=False)
        print(f"Built {len(spacecraft)} spacecraft entries -> {output_path}")

    return spacecraft


def main():
    parser = argparse.ArgumentParser(
        description="Build spacecraft.json from various sources",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --from-existing data/spacecraft.json
  %(prog)s --from-existing data/spacecraft.json --overrides data/displayNames.json
  %(prog)s --from-archive archive/mission_2024-01.json
        """
    )

    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--from-existing",
        metavar="PATH",
        help="Build from existing spacecraft.json (old format)"
    )
    source_group.add_argument(
        "--from-archive",
        metavar="PATH",
        help="Build from archive JSON (PDF extraction)"
    )

    parser.add_argument(
        "--overrides", "-d",
        metavar="PATH",
        help="Path to displayNames.json for display name overrides"
    )
    parser.add_argument(
        "--output", "-o",
        default="./data/spacecraft.json",
        help="Output path for spacecraft.json (default: ./data/spacecraft.json)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be generated without writing"
    )

    args = parser.parse_args()

    output_path = None if args.dry_run else args.output

    if args.from_existing:
        if not os.path.exists(args.from_existing):
            print(f"Error: File not found: {args.from_existing}")
            sys.exit(1)
        spacecraft = build_from_existing(
            args.from_existing,
            args.overrides,
            output_path
        )
    elif args.from_archive:
        if not os.path.exists(args.from_archive):
            print(f"Error: File not found: {args.from_archive}")
            sys.exit(1)
        spacecraft = build_from_archive(
            args.from_archive,
            output_path,
            args.overrides
        )

    if args.dry_run:
        print(f"Would generate {len(spacecraft)} spacecraft entries:")
        print(json.dumps(spacecraft, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
