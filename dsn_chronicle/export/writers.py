"""Output generation functions for DSN Chronicle."""

import csv
import json
import os
from datetime import datetime, timezone

from dsn_chronicle.core.models import SpacecraftRates, TimeSeriesObservation


def save_timeseries_csv(observations: list[TimeSeriesObservation], output_path: str) -> None:
    """Save time-series observations to CSV file."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "spacecraft", "direction", "signal_type", "rate_bps"])

        for obs in observations:
            writer.writerow([
                obs.timestamp.isoformat(),
                obs.spacecraft,
                obs.direction,
                obs.signal_type,
                obs.rate
            ])

    print(f"Saved time-series CSV: {output_path} ({len(observations)} observations)")


def save_json(rates: SpacecraftRates, output_path: str) -> None:
    """Save rates to JSON file."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(rates.to_dict(), f, indent=2)

    print(f"Saved JSON: {output_path}")


def generate_cpp_header(rates: SpacecraftRates, output_path: str) -> None:
    """Generate C++ header file with rate constants."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    all_spacecraft = sorted(set(rates.up_rates.keys()) | set(rates.down_rates.keys()))

    lines = [
        "// Auto-generated spacecraft rate data",
        f"// Generated: {datetime.now(timezone.utc).isoformat()}",
        "// Source: NASA Deep Space Network",
        "",
        "#pragma once",
        "",
        "#include <map>",
        "#include <string>",
        "#include <vector>",
        "",
        "namespace DSNRates {",
        "",
        "struct SpacecraftRate {",
        "    std::vector<float> upRates;",
        "    std::vector<float> downRates;",
        "};",
        "",
        "inline std::map<std::string, SpacecraftRate> getPlaceholderRates() {",
        "    return {",
    ]

    for i, spacecraft in enumerate(all_spacecraft):
        up = sorted(rates.up_rates.get(spacecraft, set()))
        down = sorted(rates.down_rates.get(spacecraft, set()))

        # Format rate arrays (limit to reasonable size for header)
        up_str = ", ".join(f"{r:.1f}f" for r in up[:20])
        down_str = ", ".join(f"{r:.1f}f" for r in down[:20])

        comma = "," if i < len(all_spacecraft) - 1 else ""
        lines.append(f'        {{"{spacecraft}", {{{{{up_str}}}, {{{down_str}}}}}}}{comma}')

    lines.extend([
        "    };",
        "}",
        "",
        "}  // namespace DSNRates",
        "",
    ])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Saved C++ header: {output_path}")
