"""Live data collection for DSN Chronicle."""

import os
import signal
import sqlite3
import time
from datetime import datetime, timezone
from typing import Optional

import defusedxml.ElementTree as ET

from dsn_chronicle.core.config import COLORS, SYMBOLS, POLL_INTERVAL
from dsn_chronicle.client.fetch import fetch_dsn_data
from dsn_chronicle.client.parser import parse_xml_timeseries
from dsn_chronicle.storage.database import insert_observations, get_db_stats
from dsn_chronicle.display.formatting import clear_screen, get_terminal_width
from dsn_chronicle.display.renderer import display_dsn_data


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
