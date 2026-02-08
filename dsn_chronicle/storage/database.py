"""SQLite database functions for DSN Chronicle."""

import csv
import os
import sqlite3

from dsn_chronicle.core.models import SpacecraftRates, TimeSeriesObservation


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


def insert_observations(conn: sqlite3.Connection, observations: list[TimeSeriesObservation]) -> int:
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
