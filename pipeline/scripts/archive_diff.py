#!/usr/bin/env python3
"""
Compare mission archives to identify differences between PDF extractions.
"""

import json
import argparse
from pathlib import Path


def load_archive(path: str) -> dict:
    """Load archive and return dict keyed by acronym."""
    with open(path, 'r') as f:
        data = json.load(f)
    return {entry['acronym']: entry for entry in data if entry.get('acronym')}


def compare_archives(archive1_path: str, archive2_path: str, verbose: bool = False):
    """Compare two archives and print differences."""
    arch1 = load_archive(archive1_path)
    arch2 = load_archive(archive2_path)

    name1 = Path(archive1_path).stem
    name2 = Path(archive2_path).stem

    set1 = set(arch1.keys())
    set2 = set(arch2.keys())

    only_in_1 = set1 - set2
    only_in_2 = set2 - set1
    in_both = set1 & set2

    print(f"{'='*60}")
    print(f"Archive Comparison")
    print(f"{'='*60}")
    print(f"  {name1}: {len(arch1)} missions")
    print(f"  {name2}: {len(arch2)} missions")
    print()

    print(f"{'='*60}")
    print(f"Only in {name1} ({len(only_in_1)} missions)")
    print(f"{'='*60}")
    if only_in_1:
        for acronym in sorted(only_in_1):
            entry = arch1[acronym]
            name = entry.get('mission_name', 'Unknown')
            agency = entry.get('center_agency', '?')
            print(f"  {acronym:8} [{agency:12}] {name[:50]}")
    else:
        print("  (none)")
    print()

    print(f"{'='*60}")
    print(f"Only in {name2} ({len(only_in_2)} missions)")
    print(f"{'='*60}")
    if only_in_2:
        for acronym in sorted(only_in_2):
            entry = arch2[acronym]
            name = entry.get('mission_name', 'Unknown')
            agency = entry.get('center_agency', '?')
            print(f"  {acronym:8} [{agency:12}] {name[:50]}")
    else:
        print("  (none)")
    print()

    print(f"{'='*60}")
    print(f"In both archives ({len(in_both)} missions)")
    print(f"{'='*60}")
    if verbose:
        for acronym in sorted(in_both):
            entry1 = arch1[acronym]
            entry2 = arch2[acronym]
            name = entry1.get('mission_name', entry2.get('mission_name', 'Unknown'))
            print(f"  {acronym:8} {name[:50]}")
    else:
        print(f"  (use --verbose to list all {len(in_both)} common missions)")
    print()

    # Summary
    print(f"{'='*60}")
    print(f"Summary")
    print(f"{'='*60}")
    print(f"  Total unique missions: {len(set1 | set2)}")
    print(f"  In common:             {len(in_both)}")
    print(f"  Only in {name1}:".ljust(25) + f"{len(only_in_1)}")
    print(f"  Only in {name2}:".ljust(25) + f"{len(only_in_2)}")


def main():
    parser = argparse.ArgumentParser(description="Compare mission archives")
    parser.add_argument(
        "archive1",
        nargs="?",
        default="pipeline/extractions/mission_2020-07.json",
        help="First archive (default: archive/mission_2020-07.json)"
    )
    parser.add_argument(
        "archive2",
        nargs="?",
        default="pipeline/extractions/mission_2026-01.json",
        help="Second archive (default: archive/mission_2026-01.json)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="List all common missions"
    )

    args = parser.parse_args()
    compare_archives(args.archive1, args.archive2, args.verbose)


if __name__ == "__main__":
    main()
