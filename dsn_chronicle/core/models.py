"""Data models for DSN Chronicle."""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class SpacecraftRates:
    """Holds collected rate data for all spacecraft."""

    up_rates: dict[str, set[float]] = field(default_factory=dict)
    down_rates: dict[str, set[float]] = field(default_factory=dict)

    def add_rate(self, spacecraft: str, rate: float, direction: str) -> None:
        """Add a rate observation for a spacecraft."""
        if direction == "up":
            if spacecraft not in self.up_rates:
                self.up_rates[spacecraft] = set()
            self.up_rates[spacecraft].add(rate)
        elif direction == "down":
            if spacecraft not in self.down_rates:
                self.down_rates[spacecraft] = set()
            self.down_rates[spacecraft].add(rate)

    def merge(self, other: "SpacecraftRates") -> None:
        """Merge another SpacecraftRates into this one."""
        for spacecraft, rates in other.up_rates.items():
            if spacecraft not in self.up_rates:
                self.up_rates[spacecraft] = set()
            self.up_rates[spacecraft].update(rates)

        for spacecraft, rates in other.down_rates.items():
            if spacecraft not in self.down_rates:
                self.down_rates[spacecraft] = set()
            self.down_rates[spacecraft].update(rates)

    def to_dict(self) -> dict:
        """Convert to JSON-serializable dictionary with callsigns as primary keys."""
        all_spacecraft = sorted(set(self.up_rates.keys()) | set(self.down_rates.keys()))

        spacecraft_data = {}
        for callsign in all_spacecraft:
            spacecraft_data[callsign] = {
                "up_rates": sorted(list(self.up_rates.get(callsign, set()))),
                "down_rates": sorted(list(self.down_rates.get(callsign, set()))),
            }

        return {
            "spacecraft": spacecraft_data,
            "metadata": {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "spacecraft_count": len(all_spacecraft),
                "total_up_observations": sum(len(v) for v in self.up_rates.values()),
                "total_down_observations": sum(len(v) for v in self.down_rates.values()),
            }
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SpacecraftRates":
        """Load from a dictionary (e.g., from JSON)."""
        rates = cls()

        # Handle new format (callsigns as primary keys)
        if "spacecraft" in data:
            for callsign, rate_data in data["spacecraft"].items():
                if rate_data.get("up_rates"):
                    rates.up_rates[callsign] = set(rate_data["up_rates"])
                if rate_data.get("down_rates"):
                    rates.down_rates[callsign] = set(rate_data["down_rates"])
        else:
            # Handle old format for backwards compatibility
            for spacecraft, rate_list in data.get("up_rates", {}).items():
                rates.up_rates[spacecraft] = set(rate_list)
            for spacecraft, rate_list in data.get("down_rates", {}).items():
                rates.down_rates[spacecraft] = set(rate_list)

        return rates


@dataclass
class TimeSeriesObservation:
    """A single rate observation with timestamp."""
    timestamp: datetime
    spacecraft: str
    direction: str  # "up" or "down"
    signal_type: str
    rate: float
