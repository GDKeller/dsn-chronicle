#!/usr/bin/env python3
"""
Build a comprehensive master spacecraft reference from multiple archive sources.

Combines mission data from different PDF extractions into a single reference
with status tracking, dates, and all available metadata.
"""

import json
import argparse
import os
from datetime import datetime
from pathlib import Path


def load_json(path: str) -> list | dict:
    """Load JSON file."""
    if not os.path.exists(path):
        return []
    with open(path, 'r') as f:
        return json.load(f)


def normalize_date(date_str: str) -> str | None:
    """Try to normalize date string to ISO format, or return original."""
    if not date_str:
        return None

    # Skip non-date strings
    skip_patterns = ['NET', 'TBD', 'L+', 'Launch +', '~', 'primary:', 'backup:']
    for pattern in skip_patterns:
        if pattern in date_str:
            return None  # Store as note instead

    # Try common date formats
    formats = [
        '%m/%d/%y',      # 08/25/97
        '%m/%d/%Y',      # 08/25/1997
        '%Y-%m-%d',      # 1997-08-25
        '%d/%m/%y',      # 25/08/97
        '%d/%m/%Y',      # 25/08/1997
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            # Handle 2-digit years
            if dt.year > 2050:
                dt = dt.replace(year=dt.year - 100)
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            continue

    return None


def determine_status(entry: dict, in_current: bool) -> str:
    """Determine mission status based on available data."""
    end_date = entry.get('end_date', '')

    # If in current (2026) contact list, likely active
    if in_current:
        return 'active'

    # Check end date
    if end_date:
        normalized = normalize_date(end_date)
        if normalized:
            try:
                end_dt = datetime.strptime(normalized, '%Y-%m-%d')
                if end_dt < datetime.now():
                    return 'completed'
            except ValueError:
                pass

    # Not in current list and no clear end date
    return 'unknown'


def parse_agencies(agency_str: str) -> list[str]:
    """Parse agency string into list, handling collaborations like 'GSFC/MSU'."""
    if not agency_str:
        return []

    # Split on common delimiters
    agencies = []
    for part in agency_str.replace('/', ',').replace('  ', ' ').split(','):
        part = part.strip()
        if part:
            agencies.append(part)

    return agencies


def build_master_reference(
    archives: list[str],
    current_archive: str = None,
    output_path: str = None
) -> dict:
    """
    Build master spacecraft reference from multiple archives.

    Args:
        archives: List of archive JSON paths to merge
        current_archive: Path to the "current" archive (for status detection)
        output_path: Output path for master JSON

    Returns:
        Dict of spacecraft data keyed by acronym
    """
    master = {}
    current_acronyms = set()

    # Load current archive acronyms for status detection
    if current_archive:
        current_data = load_json(current_archive)
        current_acronyms = {e.get('acronym') for e in current_data if e.get('acronym')}

    # Process each archive
    for archive_path in archives:
        archive_name = Path(archive_path).stem
        data = load_json(archive_path)

        if not data:
            print(f"Warning: Could not load {archive_path}")
            continue

        print(f"Processing {archive_name}: {len(data)} entries")

        for entry in data:
            acronym = entry.get('acronym')
            if not acronym:
                continue

            # Initialize or update master entry
            if acronym not in master:
                master[acronym] = {
                    'acronym': acronym,
                    'fullName': None,
                    'displayName': None,
                    'agencies': [],
                    'status': 'unknown',
                    'launchDate': None,
                    'endDate': None,
                    'missionType': None,
                    'sources': [],
                    'notes': []
                }

            rec = master[acronym]

            # Track source
            if archive_name not in rec['sources']:
                rec['sources'].append(archive_name)

            # Update fields (prefer non-empty values)
            mission_name = entry.get('mission_name', '').replace('\n', ' ').strip()
            if mission_name and not rec['fullName']:
                rec['fullName'] = mission_name
                rec['displayName'] = derive_display_name(acronym, mission_name)

            agency_str = entry.get('center_agency', '').strip()
            if agency_str:
                for agency in parse_agencies(agency_str):
                    if agency not in rec['agencies']:
                        rec['agencies'].append(agency)

            # Dates from legacy format
            launch_date = entry.get('launch_date', '')
            if launch_date:
                normalized = normalize_date(launch_date)
                if normalized and not rec['launchDate']:
                    rec['launchDate'] = normalized
                elif launch_date and 'NET' in launch_date:
                    note = f"Launch: {launch_date}"
                    if note not in rec['notes']:
                        rec['notes'].append(note)

            end_date = entry.get('end_date', '')
            if end_date:
                normalized = normalize_date(end_date)
                if normalized and not rec['endDate']:
                    rec['endDate'] = normalized
                elif end_date and not normalized:
                    note = f"End: {end_date}"
                    if note not in rec['notes']:
                        rec['notes'].append(note)

            # Mission type from legacy format
            mission_type = entry.get('type', '').strip()
            if mission_type and not rec['missionType']:
                rec['missionType'] = mission_type

    # Determine status for all entries
    for acronym, rec in master.items():
        in_current = acronym in current_acronyms
        rec['status'] = determine_status(rec, in_current)

    # Clean up empty notes
    for rec in master.values():
        if not rec['notes']:
            del rec['notes']

    # Sort by acronym
    master = dict(sorted(master.items()))

    if output_path:
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(master, f, indent=2, ensure_ascii=False)

        # Stats
        statuses = {}
        for rec in master.values():
            status = rec['status']
            statuses[status] = statuses.get(status, 0) + 1

        print(f"\nBuilt master reference: {output_path}")
        print(f"  Total missions: {len(master)}")
        for status, count in sorted(statuses.items()):
            print(f"  {status}: {count}")

    return master


def derive_display_name(acronym: str, full_name: str) -> str:
    """Derive short display name from full name."""
    if len(full_name) <= 20:
        return full_name

    # Check for parenthetical abbreviation
    if "(" in full_name and full_name.endswith(")"):
        paren_start = full_name.rfind("(")
        abbrev = full_name[paren_start + 1:-1]
        if len(abbrev) <= 15:
            return abbrev

    if f"({acronym})" in full_name:
        return acronym

    if len(full_name) > 40:
        return acronym

    return full_name


def main():
    parser = argparse.ArgumentParser(
        description="Build master spacecraft reference from archives",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s
  %(prog)s --output data/spacecraft_master.json
  %(prog)s archive/mission_2020-07.json archive/mission_2026-01.json
        """
    )

    parser.add_argument(
        "archives",
        nargs="*",
        default=["archive/mission_2020-07.json", "archive/mission_2026-01.json"],
        help="Archive files to merge (default: both 2020 and 2026)"
    )
    parser.add_argument(
        "--current", "-c",
        default="archive/mission_2026-01.json",
        help="Current archive for status detection (default: mission_2026-01.json)"
    )
    parser.add_argument(
        "--output", "-o",
        default="data/spacecraft_master.json",
        help="Output path (default: data/spacecraft_master.json)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print to stdout instead of writing file"
    )

    args = parser.parse_args()

    output = None if args.dry_run else args.output
    master = build_master_reference(args.archives, args.current, output)

    if args.dry_run:
        print(json.dumps(master, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
