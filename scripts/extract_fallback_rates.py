#!/usr/bin/env python3
"""Extract unique spacecraft rates from the DSN database for use as fallback/dummy data.

Standalone utility — not part of the dsn_chronicle package.

Reads the observation database and produces a JSON mapping each spacecraft
callsign to its observed uplink and downlink rates. An optional fuzzy
deduplication pass clusters rates that are within a configurable percentage
threshold, collapsing each cluster to its median value.

Usage:
    python extract_fallback_rates.py                       # fuzzy dedup (5%), rounded, pretty
    python extract_fallback_rates.py --fuzzy 3             # 3% fuzzy threshold
    python extract_fallback_rates.py --no-fuzzy            # exact unique rates, no clustering
    python extract_fallback_rates.py --no-round            # keep fractional bps
    python extract_fallback_rates.py --no-pretty           # compact JSON
    python extract_fallback_rates.py -o fallback.json      # custom output path
"""

import argparse
import json
import os
import sqlite3
import statistics
import sys
from datetime import datetime, timezone


DEFAULT_DB_PATH = "./data/dsn_timeseries.db"
DEFAULT_SPACECRAFT_DATA = "./data/spacecraft.json"
DEFAULT_OUTPUT = "./fallback_rates.json"


def fuzzy_dedup(rates: list[float], threshold_pct: float) -> list[float]:
    """Cluster sorted rates within a percentage threshold and return medians.

    Walks through the sorted list of rates, grouping consecutive values where
    each value is within `threshold_pct`% of the cluster's anchor (first value).
    Each cluster is replaced by its median.
    """
    if not rates:
        return []

    sorted_rates = sorted(rates)
    clusters: list[list[float]] = []
    current_cluster = [sorted_rates[0]]

    for rate in sorted_rates[1:]:
        anchor = current_cluster[0]
        if anchor == 0:
            # Avoid division by zero; only exact zeros cluster together
            if rate == 0:
                current_cluster.append(rate)
            else:
                clusters.append(current_cluster)
                current_cluster = [rate]
        elif ((rate - anchor) / anchor) * 100 <= threshold_pct:
            current_cluster.append(rate)
        else:
            clusters.append(current_cluster)
            current_cluster = [rate]

    clusters.append(current_cluster)

    return [round(statistics.median(c), 2) for c in clusters]


def load_spacecraft_names(path: str) -> dict[str, str]:
    """Load callsign -> display name mapping from spacecraft.json."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {
        callsign: info.get("displayName", callsign)
        for callsign, info in data.items()
    }


def query_unique_rates(conn: sqlite3.Connection) -> dict[str, dict[str, list[float]]]:
    """Query the DB for distinct rates per spacecraft per direction."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT spacecraft, direction, rate_bps
        FROM observations
        GROUP BY spacecraft, direction, rate_bps
        ORDER BY spacecraft, direction, rate_bps
    """)

    result: dict[str, dict[str, list[float]]] = {}
    for spacecraft, direction, rate in cursor:
        if spacecraft not in result:
            result[spacecraft] = {"up": [], "down": []}
        result[spacecraft][direction].append(rate)

    return result


def build_output(
    rates: dict[str, dict[str, list[float]]],
    names: dict[str, str],
    fuzzy: bool,
    threshold_pct: float,
    round_rates: bool = True,
) -> dict:
    """Build the output JSON structure."""
    spacecraft_entries = {}

    for callsign in sorted(rates):
        up = rates[callsign].get("up", [])
        down = rates[callsign].get("down", [])

        if fuzzy:
            up = fuzzy_dedup(up, threshold_pct)
            down = fuzzy_dedup(down, threshold_pct)
        else:
            up = sorted(set(up))
            down = sorted(set(down))

        if round_rates:
            up = sorted(set(round(v) for v in up))
            down = sorted(set(round(v) for v in down))

        entry: dict = {}
        name = names.get(callsign)
        if name and name != callsign:
            entry["name"] = name
        entry["up_rates"] = up
        entry["down_rates"] = down

        spacecraft_entries[callsign] = entry

    total_up = sum(len(e["up_rates"]) for e in spacecraft_entries.values())
    total_down = sum(len(e["down_rates"]) for e in spacecraft_entries.values())

    return {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source": "DSN Chronicle observation database",
            "spacecraft_count": len(spacecraft_entries),
            "total_up_rates": total_up,
            "total_down_rates": total_down,
            "rounded": round_rates,
            "fuzzy_dedup": fuzzy,
            **({"threshold_pct": threshold_pct} if fuzzy else {}),
        },
        "spacecraft": spacecraft_entries,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract unique spacecraft rates from the DSN database for fallback/dummy data.",
    )
    parser.add_argument(
        "--db",
        default=DEFAULT_DB_PATH,
        help=f"SQLite database path (default: {DEFAULT_DB_PATH})",
    )
    parser.add_argument(
        "--spacecraft-data",
        default=DEFAULT_SPACECRAFT_DATA,
        help=f"Spacecraft metadata JSON (default: {DEFAULT_SPACECRAFT_DATA})",
    )
    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_OUTPUT,
        help=f"Output JSON path (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--fuzzy",
        nargs="?",
        type=float,
        const=5.0,
        default=5.0,
        metavar="PCT",
        help="Fuzzy dedup threshold percentage (default: 5.0)",
    )
    parser.add_argument(
        "--no-fuzzy",
        action="store_true",
        help="Disable fuzzy deduplication; output exact unique rates",
    )
    parser.add_argument(
        "--no-round",
        action="store_true",
        help="Keep fractional bps values (default: round to nearest integer)",
    )
    parser.add_argument(
        "--no-pretty",
        action="store_true",
        help="Compact JSON output (default: pretty-printed)",
    )
    args = parser.parse_args()

    if not os.path.exists(args.db):
        print(f"Error: database not found: {args.db}", file=sys.stderr)
        sys.exit(1)

    conn = sqlite3.connect(args.db)
    rates = query_unique_rates(conn)
    conn.close()

    fuzzy = not args.no_fuzzy
    threshold = args.fuzzy if fuzzy else 0.0

    names = load_spacecraft_names(args.spacecraft_data)
    output = build_output(rates, names, fuzzy, threshold, not args.no_round)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2 if not args.no_pretty else None)

    meta = output["metadata"]
    mode = f"fuzzy ({threshold}%)" if fuzzy else "exact"
    print(f"Extracted {meta['spacecraft_count']} spacecraft ({mode})")
    print(f"  Up rates:   {meta['total_up_rates']}")
    print(f"  Down rates: {meta['total_down_rates']}")
    print(f"  Written to: {args.output}")


if __name__ == "__main__":
    main()
