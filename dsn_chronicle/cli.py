"""Command-line interface for DSN Chronicle."""

import argparse
import glob
import os
import sqlite3
import sys

from dsn_chronicle.core.config import (
    DEFAULT_ARCHIVE_DIR, DEFAULT_OUTPUT_DIR, DEFAULT_SPACECRAFT_DATA,
    DEFAULT_DB_PATH, POLL_INTERVAL,
)
from dsn_chronicle.data.loaders import (
    load_spacecraft_data, load_spacecraft_names, load_antenna_data,
)
from dsn_chronicle.storage.database import (
    init_database, get_db_stats, get_unique_rates_from_db,
    export_timeseries_from_db, insert_observations,
)
from dsn_chronicle.collector.live import collect_live
from dsn_chronicle.export.writers import save_json, generate_cpp_header
from dsn_chronicle.display.formatting import get_timestamped_filename
from dsn_chronicle.client.parser import parse_xml_timeseries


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

    subparsers = parser.add_subparsers(dest="command")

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

    # Default to "live -H -c" when no command is given
    if args.command is None:
        args = parser.parse_args(["live", "-H", "-c"])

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
