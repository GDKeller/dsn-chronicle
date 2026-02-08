"""Display rendering functions for DSN Chronicle."""

import defusedxml.ElementTree as ET

from dsn_chronicle.core.config import COLORS, BOX_CHARS, SYMBOLS
from dsn_chronicle.display.formatting import (
    format_rate, visible_width, pad_to_width, get_terminal_width,
)
from dsn_chronicle.data.flags import get_spacecraft_flag
from dsn_chronicle.data.loaders import get_sorted_antenna_ids


def format_dish_block(
    dish,
    spacecraft_names: dict[str, str],
    max_width: int,
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    antenna_info: dict = None
) -> list[str]:
    """Format a single dish's data as a list of lines.

    Args:
        antenna_info: Optional dict with antenna metadata (size, type, name).
                      If type == "main", uses diamond symbols instead of triangles.
    """
    if spacecraft_data is None:
        spacecraft_data = {}
    lines = []
    c = COLORS if color else {k: "" for k in COLORS}  # Empty strings if no color

    dish_name = dish.attrib.get("name", "Unknown")

    # Check if this is a main antenna (70m dish)
    is_main = antenna_info and antenna_info.get("type") == "main"

    # Check ahead if this dish has any displayable signals
    down_signals = dish.findall("downSignal")
    up_signals = dish.findall("upSignal")

    has_displayable = False
    for signal in down_signals + up_signals:
        signal_type = signal.get("signalType", "")
        data_rate = signal.get("dataRate", "")
        is_data = signal_type == "data"

        if show_all or is_data:
            if data_rate:
                try:
                    if float(data_rate) > 0:
                        has_displayable = True
                        break
                except ValueError:
                    pass

    # Use different symbols for active vs inactive dishes
    # Main antennas (70m) use stars, regular use circles
    if has_displayable:
        symbol = SYMBOLS['main_active'] if is_main else SYMBOLS['dish_active']
        lines.append(f"{c['bright_cyan']}{symbol} Dish: {dish_name}{c['reset']}")
    else:
        symbol = SYMBOLS['main_inactive'] if is_main else SYMBOLS['dish_inactive']
        lines.append(f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}")

    # Collect all signals grouped by spacecraft
    down_signals = dish.findall("downSignal")
    up_signals = dish.findall("upSignal")

    # Get targets
    targets = dish.findall("target")
    target_ids = [t.attrib.get("name", "") for t in targets]

    if not targets and not down_signals and not up_signals:
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")
        return lines

    # Group signals by spacecraft ID
    signals_by_craft = {}

    for signal in down_signals:
        spacecraft_id = signal.get("spacecraft", "")
        if spacecraft_id not in signals_by_craft:
            signals_by_craft[spacecraft_id] = {"down": [], "up": []}
        signals_by_craft[spacecraft_id]["down"].append(signal)

    for signal in up_signals:
        spacecraft_id = signal.get("spacecraft", "")
        if spacecraft_id not in signals_by_craft:
            signals_by_craft[spacecraft_id] = {"down": [], "up": []}
        signals_by_craft[spacecraft_id]["up"].append(signal)

    # Add targets that might not have signals
    for tid in target_ids:
        if tid and tid not in signals_by_craft:
            signals_by_craft[tid] = {"down": [], "up": []}

    if not signals_by_craft:
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")
        return lines

    has_any_data = False

    # Display each spacecraft with its signals
    for spacecraft_id, signals in signals_by_craft.items():
        sc_name = spacecraft_names.get(spacecraft_id, spacecraft_id) if spacecraft_id else "(unknown)"
        flag = get_spacecraft_flag(spacecraft_id, spacecraft_data, text_flags) if spacecraft_id else ""

        # Truncate long names
        display_name = sc_name
        if len(display_name) > max_width - 4:
            display_name = display_name[:max_width - 7] + "..."

        # Add flag before name if available
        if flag:
            display_name = f"{flag} {display_name}"

        craft_lines = []

        # Process down signals for this craft
        for signal in signals["down"]:
            signal_type = signal.get("signalType", "?")
            data_rate = signal.get("dataRate", "")
            is_data = signal_type == "data"

            if is_data:
                has_any_data = True

            if not show_all and not is_data:
                continue

            rate_str = ""
            if data_rate:
                try:
                    rate_val = float(data_rate)
                    rate_str = format_rate(rate_val) if rate_val > 0 else ""
                except ValueError:
                    pass

            # Skip signals without a rate unless show_all
            if not rate_str and not show_all:
                continue

            arrow = f"{c['green']}{SYMBOLS['down']}{c['reset']}"
            if rate_str:
                craft_lines.append(f"    {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
            elif show_all:
                type_tag = f"{c['dim']}[{signal_type[:4]}]{c['reset']}"
                craft_lines.append(f"    {arrow} {type_tag}")

        # Process up signals for this craft
        for signal in signals["up"]:
            signal_type = signal.get("signalType", "?")
            data_rate = signal.get("dataRate", "")
            is_data = signal_type == "data"

            if is_data:
                has_any_data = True

            if not show_all and not is_data:
                continue

            rate_str = ""
            if data_rate:
                try:
                    rate_val = float(data_rate)
                    rate_str = format_rate(rate_val) if rate_val > 0 else ""
                except ValueError:
                    pass

            # Skip signals without a rate unless show_all
            if not rate_str and not show_all:
                continue

            arrow = f"{c['magenta']}{SYMBOLS['up']}{c['reset']}"
            if rate_str:
                craft_lines.append(f"    {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
            elif show_all:
                type_tag = f"{c['dim']}[{signal_type[:4]}]{c['reset']}"
                craft_lines.append(f"    {arrow} {type_tag}")

        # Only show spacecraft if it has signals to display (or show_all)
        if craft_lines or show_all:
            lines.append(f"  {c['white']}{display_name}{c['reset']}")
            lines.extend(craft_lines)
            if not craft_lines:
                idle = SYMBOLS['idle']
                lines.append(f"    {c['dim']}{idle} {idle} {idle}{c['reset']}")

    # If nothing was shown
    if len(lines) == 1:  # Only dish name
        idle = SYMBOLS['idle']
        lines.append(f"  {c['dim']}{idle} {idle} {idle}{c['reset']}")

    return lines


def format_idle_dish(
    dish_name: str,
    color: bool = False,
    antenna_info: dict = None
) -> list[str]:
    """Format an idle dish (not in API response) as a list of lines."""
    c = COLORS if color else {k: "" for k in COLORS}
    is_main = antenna_info and antenna_info.get("type") == "main"
    # Main antennas use diamond, regular use circle
    symbol = SYMBOLS['main_idle'] if is_main else SYMBOLS['dish_idle']
    idle = SYMBOLS['idle']

    return [
        f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}",
        f"  {c['dim']}{idle} {idle} {idle}{c['reset']}"
    ]


def display_dsn_data_horizontal(
    content: bytes,
    spacecraft_names: dict[str, str],
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    ascii_mode: bool = False,
    short_names: bool = False,
    antenna_data: dict[str, dict] = None
) -> None:
    """Display DSN data with stations side-by-side."""
    if spacecraft_data is None:
        spacecraft_data = {}
    if antenna_data is None:
        antenna_data = {}
    c = COLORS if color else {k: "" for k in COLORS}
    box = BOX_CHARS["ascii"] if ascii_mode else BOX_CHARS["unicode"]

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print("Failed to parse XML")
        return

    # Collect station data from API - build dict of dishes by name for lookup
    api_stations = {}
    current_station = None

    for child in root:
        if child.tag == "station":
            current_station = child.attrib.get("friendlyName", "Unknown")
            api_stations[current_station] = {}
        elif child.tag == "dish" and current_station:
            dish_name = child.attrib.get("name", "Unknown")
            api_stations[current_station][dish_name] = child

    # Use static antenna list if available, otherwise fall back to API stations
    # Canonical station order: Goldstone, Madrid, Canberra
    station_order = ["Goldstone", "Madrid", "Canberra"]
    if antenna_data:
        available = set(antenna_data.keys())
    elif api_stations:
        available = set(api_stations.keys())
    else:
        print("No station data available")
        return
    station_names = [s for s in station_order if s in available]

    # Calculate column widths
    # Separator is " │ " (space + vertical + space = 3 visible chars)
    # Edge verticals with padding: "│ " on left (2 chars), " │" on right (2 chars)
    # Vertical line uses dim color to match the horizontal separator
    sep = f" {c['dim']}{box['vertical']}{c['reset']} "
    edge_left = f"{c['dim']}{box['vertical']}{c['reset']} "
    edge_right = f" {c['dim']}{box['vertical']}{c['reset']}"
    term_width = get_terminal_width()
    num_stations = len(station_names)
    # Account for edge verticals with padding (4 chars total) and column separators (3 chars each)
    available_width = term_width - 4 - (num_stations - 1) * 3
    base_col_width = available_width // num_stations
    remainder = available_width % num_stations
    # Distribute remainder across first N columns (each gets 1 extra char)
    col_widths = [max(base_col_width + (1 if i < remainder else 0), 25) for i in range(num_stations)]

    # Print station headers
    # Station country names
    station_countries = {
        "Goldstone": "USA",
        "Madrid": "Spain",
        "Canberra": "Australia",
    }
    headers = []
    for i, name in enumerate(station_names):
        # Use short names (GDSCC/MDSCC/CDSCC) if flag is set, otherwise full names with country
        if short_names:
            display_name = name.replace("Goldstone", "GDSCC").replace("Canberra", "CDSCC").replace("Madrid", "MDSCC")
        else:
            country = station_countries.get(name, "")
            display_name = f"{name}, {country}" if country else name
        header = f"{c['bold']}{c['cyan']}{display_name}{c['reset']}"
        headers.append(header.center(col_widths[i] + len(c['bold']) + len(c['cyan']) + len(c['reset'])))

    # Top border line with corners and T-junctions
    h = box['horizontal']
    down_t = box['down_t']
    top_left = box['top_left']
    top_right = box['top_right']
    top_junction = h + down_t + h  # ─┬─ (3 chars to match " │ ")
    top_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after corner and before corner to account for edge padding
    top_line = top_left + h + top_junction.join(top_line_parts) + h + top_right
    print(f"{c['dim']}{top_line}{c['reset']}")

    print(f"{edge_left}{sep.join(headers)}{edge_right}")

    # Build separator line with cross intersections where vertical lines pass through
    # The column separator is " │ " (3 chars), so junction must be "─┼─" (3 chars) to align
    h = box['horizontal']
    cross = box['cross']
    # Use T-junctions at the edges where horizontal meets vertical
    left_t = "\u251C" if not ascii_mode else "+"   # ├ BOX DRAWINGS LIGHT VERTICAL AND RIGHT
    right_t = "\u2524" if not ascii_mode else "+"  # ┤ BOX DRAWINGS LIGHT VERTICAL AND LEFT
    junction = h + cross + h  # ─┼─ (3 chars to match " │ ")
    sep_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after left T and before right T to account for edge padding
    sep_line = left_t + h + junction.join(sep_line_parts) + h + right_t
    print(f"{c['dim']}{sep_line}{c['reset']}")

    # Format each station's dishes into columns
    station_columns = []
    for station_idx, name in enumerate(station_names):
        column_lines = []

        # Get antenna list: static list if available, otherwise from API
        # Sort with main antennas first, then by ID for consistent ordering
        if antenna_data and name in antenna_data:
            antenna_ids = get_sorted_antenna_ids(antenna_data[name])
        elif name in api_stations:
            antenna_ids = sorted(api_stations[name].keys())
        else:
            antenna_ids = []

        for i, antenna_id in enumerate(antenna_ids):
            # Get antenna metadata from static data
            antenna_info = antenna_data.get(name, {}).get(antenna_id) if antenna_data else None

            # Check if antenna is in API response
            api_dish = api_stations.get(name, {}).get(antenna_id)

            if api_dish is not None:
                # Antenna is in API - format with signals
                dish_lines = format_dish_block(
                    api_dish, spacecraft_names, col_widths[station_idx],
                    show_all, color, spacecraft_data, text_flags, antenna_info
                )
            else:
                # Antenna not in API - completely idle
                dish_lines = format_idle_dish(antenna_id, color, antenna_info)

            column_lines.extend(dish_lines)
            # Add empty line between dishes (but not after last dish)
            if i < len(antenna_ids) - 1:
                column_lines.append("")
        station_columns.append(column_lines)

    # Find max lines
    max_lines = max(len(col) for col in station_columns) if station_columns else 0

    # Pad columns to same length
    for col in station_columns:
        while len(col) < max_lines:
            col.append("")

    # Print side by side with edge verticals
    for i in range(max_lines):
        row_parts = []
        for col_idx, col in enumerate(station_columns):
            cell = col[i] if i < len(col) else ""
            # Pad to column width (accounting for color codes and emoji width)
            cell = pad_to_width(cell, col_widths[col_idx])
            row_parts.append(cell)
        print(f"{edge_left}{sep.join(row_parts)}{edge_right}")

    # Bottom border line with corners
    bottom_left = box['bottom_left']
    bottom_right = box['bottom_right']
    up_t = box['up_t']
    bottom_junction = h + up_t + h  # ─┴─ (3 chars to match " │ ")
    bottom_line_parts = [h * col_widths[i] for i in range(num_stations)]
    # Add extra ─ after corner and before corner to account for edge padding
    bottom_line = bottom_left + h + bottom_junction.join(bottom_line_parts) + h + bottom_right
    print(f"{c['dim']}{bottom_line}{c['reset']}")


def display_dsn_data(
    content: bytes,
    spacecraft_names: dict[str, str],
    horizontal: bool = False,
    show_all: bool = False,
    color: bool = False,
    spacecraft_data: dict[str, dict] = None,
    text_flags: bool = False,
    ascii_mode: bool = False,
    short_names: bool = False,
    antenna_data: dict[str, dict] = None
) -> None:
    """Display DSN data in human-readable format."""
    if spacecraft_data is None:
        spacecraft_data = {}
    if antenna_data is None:
        antenna_data = {}
    if horizontal:
        # Always use text flags in horizontal mode - emoji flags have rendering
        # bugs in Terminal.app that cause blank lines and alignment issues
        display_dsn_data_horizontal(content, spacecraft_names, show_all, color, spacecraft_data, text_flags=True, ascii_mode=ascii_mode, short_names=short_names, antenna_data=antenna_data)
        return

    c = COLORS if color else {k: "" for k in COLORS}
    box = BOX_CHARS["ascii"] if ascii_mode else BOX_CHARS["unicode"]

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print("Failed to parse XML")
        return

    line_char = box["horizontal"]
    current_station_name = None
    for child in root:
        if child.tag == "station":
            current_station_name = child.attrib.get('friendlyName', 'Unknown')
            print()
            print(f"{c['dim']}{line_char * 50}{c['reset']}")
            print(f"{c['bold']}{c['cyan']}{SYMBOLS['location']} STATION: {current_station_name}{c['reset']}")
            print(f"{c['dim']}{line_char * 50}{c['reset']}")

        elif child.tag == "dish":
            print()

            # Collect signals grouped by spacecraft
            down_signals = child.findall("downSignal")
            up_signals = child.findall("upSignal")
            targets = child.findall("target")
            target_ids = [t.attrib.get("name", "") for t in targets]

            # Check ahead if this dish has any displayable signals
            has_displayable = False
            for signal in down_signals + up_signals:
                signal_type = signal.get("signalType", "")
                data_rate = signal.get("dataRate", "")
                is_data = signal_type == "data"

                if show_all or is_data:
                    if data_rate:
                        try:
                            if float(data_rate) > 0:
                                has_displayable = True
                                break
                        except ValueError:
                            pass

            # Dim dish name if no displayable signals
            dish_name = child.attrib.get('name', 'Unknown')
            # Check if this is a main antenna
            antenna_info = antenna_data.get(current_station_name, {}).get(dish_name) if current_station_name else None
            is_main = antenna_info and antenna_info.get("type") == "main"
            # Main antennas use stars, regular use circles
            if has_displayable:
                symbol = SYMBOLS['main_active'] if is_main else SYMBOLS['dish_active']
                print(f"{c['bright_cyan']}{symbol} Dish: {dish_name}{c['reset']}")
            else:
                symbol = SYMBOLS['main_inactive'] if is_main else SYMBOLS['dish_inactive']
                print(f"{c['dim']}{symbol} Dish: {dish_name}{c['reset']}")

            if not targets and not down_signals and not up_signals:
                idle = SYMBOLS['idle']
                print(f"   {c['dim']}{idle} {idle} {idle}{c['reset']}")
                continue

            # Group signals by spacecraft ID
            signals_by_craft = {}

            for signal in down_signals:
                spacecraft_id = signal.get("spacecraft", "")
                if spacecraft_id not in signals_by_craft:
                    signals_by_craft[spacecraft_id] = {"down": [], "up": []}
                signals_by_craft[spacecraft_id]["down"].append(signal)

            for signal in up_signals:
                spacecraft_id = signal.get("spacecraft", "")
                if spacecraft_id not in signals_by_craft:
                    signals_by_craft[spacecraft_id] = {"down": [], "up": []}
                signals_by_craft[spacecraft_id]["up"].append(signal)

            # Add targets that might not have signals
            for tid in target_ids:
                if tid and tid not in signals_by_craft:
                    signals_by_craft[tid] = {"down": [], "up": []}

            if not signals_by_craft:
                print(f"   {c['dim']}(no target){c['reset']}")
                continue

            has_any_data = False
            shown_any = False

            # Display each spacecraft with its signals
            for spacecraft_id, signals in signals_by_craft.items():
                sc_name = spacecraft_names.get(spacecraft_id, spacecraft_id) if spacecraft_id else "(unknown)"
                flag = get_spacecraft_flag(spacecraft_id, spacecraft_data, text_flags) if spacecraft_id else ""
                display_name = f"{flag} {sc_name}" if flag else sc_name
                craft_output = []

                # Process down signals
                for signal in signals["down"]:
                    signal_type = signal.get("signalType", "?")
                    data_rate = signal.get("dataRate", "")
                    is_data = signal_type == "data"

                    if is_data:
                        has_any_data = True

                    if not show_all and not is_data:
                        continue

                    rate_str = ""
                    if data_rate:
                        try:
                            rate_val = float(data_rate)
                            rate_str = format_rate(rate_val) if rate_val > 0 else ""
                        except ValueError:
                            pass

                    # Skip signals without a rate unless show_all
                    if not rate_str and not show_all:
                        continue

                    arrow = f"{c['green']}{SYMBOLS['down']}{c['reset']}"
                    if rate_str:
                        craft_output.append(f"      {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
                    elif show_all:
                        type_tag = f"{c['dim']}[{signal_type}]{c['reset']}"
                        craft_output.append(f"      {arrow} {type_tag}")

                # Process up signals
                for signal in signals["up"]:
                    signal_type = signal.get("signalType", "?")
                    data_rate = signal.get("dataRate", "")
                    is_data = signal_type == "data"

                    if is_data:
                        has_any_data = True

                    if not show_all and not is_data:
                        continue

                    rate_str = ""
                    if data_rate:
                        try:
                            rate_val = float(data_rate)
                            rate_str = format_rate(rate_val) if rate_val > 0 else ""
                        except ValueError:
                            pass

                    # Skip signals without a rate unless show_all
                    if not rate_str and not show_all:
                        continue

                    arrow = f"{c['magenta']}{SYMBOLS['up']}{c['reset']}"
                    if rate_str:
                        craft_output.append(f"      {arrow} {c['bright_yellow']}{rate_str}{c['reset']}")
                    elif show_all:
                        type_tag = f"{c['dim']}[{signal_type}]{c['reset']}"
                        craft_output.append(f"      {arrow} {type_tag}")

                # Only show spacecraft if it has signals to display
                if craft_output or show_all:
                    print(f"   {c['white']}{display_name}{c['reset']}")
                    for line in craft_output:
                        print(line)
                    if not craft_output:
                        print(f"      {c['dim']}(no signals){c['reset']}")
                    shown_any = True

            if not shown_any:
                if not show_all and not has_any_data:
                    print(f"   {c['dim']}(no data signals){c['reset']}")
                else:
                    print(f"   {c['dim']}(no signals){c['reset']}")

            print(f"   {c['dim']}{'-' * 40}{c['reset']}")
