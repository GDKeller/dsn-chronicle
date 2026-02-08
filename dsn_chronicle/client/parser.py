"""XML parsing functions for DSN Chronicle."""

from datetime import datetime, timezone

import defusedxml.ElementTree as ET

from dsn_chronicle.core.models import SpacecraftRates, TimeSeriesObservation


def extract_data_signals(dish_element, direction: str):
    """
    Extract valid data signals from a dish element.

    Yields (spacecraft, rate) tuples for signals where:
    - spacecraft ID is present
    - dataRate is present and > 0
    - signalType is "data"

    Args:
        dish_element: XML element representing a dish
        direction: "down" for downSignal, "up" for upSignal
    """
    tag = "downSignal" if direction == "down" else "upSignal"
    for signal in dish_element.findall(tag):
        spacecraft = signal.get("spacecraft")
        data_rate = signal.get("dataRate")
        signal_type = signal.get("signalType", "")

        if spacecraft and data_rate and signal_type == "data":
            try:
                rate = float(data_rate)
                if rate > 0:
                    yield spacecraft, rate
            except ValueError:
                continue


def parse_xml_timeseries(content: bytes) -> list[TimeSeriesObservation]:
    """Parse DSN XML and return timestamped observations."""
    observations = []

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return observations

    # Get timestamp
    timestamp_elem = root.find("timestamp")
    if timestamp_elem is None or not timestamp_elem.text:
        return observations

    ts = int(timestamp_elem.text) // 1000
    dt = datetime.fromtimestamp(ts, tz=timezone.utc)

    for child in root:
        if child.tag != "dish":
            continue

        for spacecraft, rate in extract_data_signals(child, "down"):
            observations.append(TimeSeriesObservation(
                timestamp=dt,
                spacecraft=spacecraft,
                direction="down",
                signal_type="data",
                rate=rate
            ))

        for spacecraft, rate in extract_data_signals(child, "up"):
            observations.append(TimeSeriesObservation(
                timestamp=dt,
                spacecraft=spacecraft,
                direction="up",
                signal_type="data",
                rate=rate
            ))

    return observations


def parse_xml_content(content: bytes, debug: bool = False) -> SpacecraftRates:
    """Parse DSN XML content and extract signal rates."""
    rates = SpacecraftRates()

    try:
        root = ET.fromstring(content)
    except ET.ParseError as e:
        print(f"  XML parse error: {e}")
        return rates

    # Iterate same way as display - direct children of root
    for child in root:
        if child.tag != "dish":
            continue

        if debug:
            # Debug mode: verbose logging of all signals
            for signal in child.findall("downSignal"):
                spacecraft = signal.get("spacecraft")
                data_rate = signal.get("dataRate")
                signal_type = signal.get("signalType")
                print(f"  [DEBUG] down: sc={spacecraft}, rate={data_rate}, type={signal_type}")
                if spacecraft and data_rate and signal_type == "data":
                    try:
                        rate = float(data_rate)
                        if rate > 0:
                            rates.add_rate(spacecraft, rate, "down")
                            print(f"  [DEBUG] -> COLLECTED down {spacecraft} {rate}")
                    except ValueError:
                        pass
            for signal in child.findall("upSignal"):
                spacecraft = signal.get("spacecraft")
                data_rate = signal.get("dataRate")
                signal_type = signal.get("signalType")
                print(f"  [DEBUG] up: sc={spacecraft}, rate={data_rate}, type={signal_type}")
                if spacecraft and data_rate and signal_type == "data":
                    try:
                        rate = float(data_rate)
                        if rate > 0:
                            rates.add_rate(spacecraft, rate, "up")
                            print(f"  [DEBUG] -> COLLECTED up {spacecraft} {rate}")
                    except ValueError:
                        pass
        else:
            # Normal mode: use shared helper
            for spacecraft, rate in extract_data_signals(child, "down"):
                rates.add_rate(spacecraft, rate, "down")
            for spacecraft, rate in extract_data_signals(child, "up"):
                rates.add_rate(spacecraft, rate, "up")

    return rates


def parse_xml_file(filepath: str) -> SpacecraftRates:
    """Parse a single XML file."""
    with open(filepath, "rb") as f:
        return parse_xml_content(f.read())
