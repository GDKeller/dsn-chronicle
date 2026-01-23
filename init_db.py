#!/usr/bin/env python3
"""
Initialize SQLite database for DSN time-series data.
Creates schema and imports existing CSV files.
"""

import csv
import glob
import os
import sqlite3
from datetime import datetime

DEFAULT_DB_PATH = "./data/dsn_timeseries.db"
DEFAULT_CSV_DIR = "./data"


def create_schema(conn: sqlite3.Connection) -> None:
    """Create database tables."""
    conn.executescript("""
        -- Observations table: one row per rate measurement
        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            spacecraft TEXT NOT NULL,
            direction TEXT NOT NULL CHECK (direction IN ('up', 'down')),
            signal_type TEXT NOT NULL,
            rate_bps REAL NOT NULL,
            UNIQUE(timestamp, spacecraft, direction, signal_type, rate_bps)
        );

        -- Index for common queries
        CREATE INDEX IF NOT EXISTS idx_observations_timestamp ON observations(timestamp);
        CREATE INDEX IF NOT EXISTS idx_observations_spacecraft ON observations(spacecraft);
        CREATE INDEX IF NOT EXISTS idx_observations_ts_sc ON observations(timestamp, spacecraft);
    """)
    conn.commit()
    print("Schema created.")


def import_csv(conn: sqlite3.Connection, csv_path: str) -> int:
    """Import a CSV file into the database. Returns count of new rows."""
    cursor = conn.cursor()
    inserted = 0
    skipped = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                cursor.execute("""
                    INSERT OR IGNORE INTO observations
                    (timestamp, spacecraft, direction, signal_type, rate_bps)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    row["timestamp"],
                    row["spacecraft"],
                    row["direction"],
                    row["signal_type"],
                    float(row["rate_bps"])
                ))
                if cursor.rowcount > 0:
                    inserted += 1
                else:
                    skipped += 1
            except (KeyError, ValueError) as e:
                print(f"  Skipping invalid row: {e}")

    conn.commit()
    return inserted, skipped


def get_stats(conn: sqlite3.Connection) -> dict:
    """Get database statistics."""
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM observations")
    total_rows = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT timestamp) FROM observations")
    unique_timestamps = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT spacecraft) FROM observations")
    unique_spacecraft = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM observations")
    min_ts, max_ts = cursor.fetchone()

    cursor.execute("""
        SELECT spacecraft, COUNT(*) as cnt
        FROM observations
        GROUP BY spacecraft
        ORDER BY cnt DESC
    """)
    by_spacecraft = cursor.fetchall()

    return {
        "total_rows": total_rows,
        "unique_timestamps": unique_timestamps,
        "unique_spacecraft": unique_spacecraft,
        "time_range": (min_ts, max_ts),
        "by_spacecraft": by_spacecraft,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Initialize DSN time-series database")
    parser.add_argument(
        "--db", "-d",
        default=DEFAULT_DB_PATH,
        help=f"Database path (default: {DEFAULT_DB_PATH})"
    )
    parser.add_argument(
        "--csv-dir", "-c",
        default=DEFAULT_CSV_DIR,
        help=f"Directory containing CSV files (default: {DEFAULT_CSV_DIR})"
    )
    parser.add_argument(
        "--stats-only", "-s",
        action="store_true",
        help="Only show database stats, don't import"
    )

    args = parser.parse_args()

    # Ensure directory exists
    os.makedirs(os.path.dirname(args.db) or ".", exist_ok=True)

    # Connect to database
    conn = sqlite3.connect(args.db)
    print(f"Database: {args.db}")

    # Create schema
    create_schema(conn)

    if not args.stats_only:
        # Find and import CSV files
        csv_files = sorted(glob.glob(os.path.join(args.csv_dir, "timeseries_*.csv")))

        if not csv_files:
            print(f"No timeseries CSV files found in {args.csv_dir}")
        else:
            print(f"\nFound {len(csv_files)} CSV file(s) to import:")
            total_inserted = 0
            total_skipped = 0

            for csv_path in csv_files:
                filename = os.path.basename(csv_path)
                inserted, skipped = import_csv(conn, csv_path)
                total_inserted += inserted
                total_skipped += skipped
                print(f"  {filename}: {inserted} new, {skipped} duplicates")

            print(f"\nImport complete: {total_inserted} new rows, {total_skipped} duplicates skipped")

    # Show stats
    print("\n" + "=" * 50)
    print("Database Statistics")
    print("=" * 50)

    stats = get_stats(conn)
    print(f"Total observations: {stats['total_rows']:,}")
    print(f"Unique timestamps:  {stats['unique_timestamps']:,}")
    print(f"Unique spacecraft:  {stats['unique_spacecraft']}")

    if stats['time_range'][0]:
        print(f"Time range:         {stats['time_range'][0]}")
        print(f"                    {stats['time_range'][1]}")

    if stats['by_spacecraft']:
        print("\nObservations by spacecraft:")
        for sc, count in stats['by_spacecraft']:
            print(f"  {sc:8} {count:,}")

    conn.close()
    print("\nDone!")


if __name__ == "__main__":
    main()
