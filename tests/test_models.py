"""Tests for SpacecraftRates data class."""

import pytest
from dsn_chronicle.core.models import SpacecraftRates


class TestSpacecraftRates:
    """Tests for SpacecraftRates class."""

    def test_add_rate_down(self):
        """Test adding a downlink rate."""
        rates = SpacecraftRates()
        rates.add_rate("VGR1", 160.0, "down")

        assert "VGR1" in rates.down_rates
        assert 160.0 in rates.down_rates["VGR1"]
        assert "VGR1" not in rates.up_rates

    def test_add_rate_up(self):
        """Test adding an uplink rate."""
        rates = SpacecraftRates()
        rates.add_rate("VGR1", 16.0, "up")

        assert "VGR1" in rates.up_rates
        assert 16.0 in rates.up_rates["VGR1"]
        assert "VGR1" not in rates.down_rates

    def test_add_multiple_rates_same_spacecraft(self):
        """Test adding multiple rates for same spacecraft."""
        rates = SpacecraftRates()
        rates.add_rate("VGR1", 160.0, "down")
        rates.add_rate("VGR1", 320.0, "down")
        rates.add_rate("VGR1", 160.0, "down")  # Duplicate

        assert len(rates.down_rates["VGR1"]) == 2  # Set deduplicates
        assert 160.0 in rates.down_rates["VGR1"]
        assert 320.0 in rates.down_rates["VGR1"]

    def test_add_rate_invalid_direction(self):
        """Test that invalid direction is silently ignored."""
        rates = SpacecraftRates()
        rates.add_rate("VGR1", 160.0, "invalid")

        assert len(rates.up_rates) == 0
        assert len(rates.down_rates) == 0

    def test_merge(self):
        """Test merging two SpacecraftRates objects."""
        rates1 = SpacecraftRates()
        rates1.add_rate("VGR1", 160.0, "down")
        rates1.add_rate("VGR1", 16.0, "up")

        rates2 = SpacecraftRates()
        rates2.add_rate("VGR1", 320.0, "down")
        rates2.add_rate("JWST", 28000000.0, "down")

        rates1.merge(rates2)

        assert len(rates1.down_rates["VGR1"]) == 2
        assert "JWST" in rates1.down_rates
        assert 28000000.0 in rates1.down_rates["JWST"]

    def test_to_dict(self):
        """Test conversion to dictionary."""
        rates = SpacecraftRates()
        rates.add_rate("VGR1", 160.0, "down")
        rates.add_rate("VGR1", 16.0, "up")

        result = rates.to_dict()

        assert "spacecraft" in result
        assert "metadata" in result
        assert "VGR1" in result["spacecraft"]
        assert result["spacecraft"]["VGR1"]["down_rates"] == [160.0]
        assert result["spacecraft"]["VGR1"]["up_rates"] == [16.0]
        assert result["metadata"]["spacecraft_count"] == 1

    def test_from_dict_new_format(self):
        """Test loading from new format dictionary."""
        data = {
            "spacecraft": {
                "VGR1": {
                    "up_rates": [16.0],
                    "down_rates": [160.0, 320.0]
                }
            },
            "metadata": {}
        }

        rates = SpacecraftRates.from_dict(data)

        assert "VGR1" in rates.up_rates
        assert 16.0 in rates.up_rates["VGR1"]
        assert len(rates.down_rates["VGR1"]) == 2

    def test_from_dict_old_format(self):
        """Test loading from old format dictionary (backwards compatibility)."""
        data = {
            "up_rates": {"VGR1": [16.0]},
            "down_rates": {"VGR1": [160.0]}
        }

        rates = SpacecraftRates.from_dict(data)

        assert "VGR1" in rates.up_rates
        assert 16.0 in rates.up_rates["VGR1"]

    def test_roundtrip(self):
        """Test to_dict -> from_dict roundtrip."""
        original = SpacecraftRates()
        original.add_rate("VGR1", 160.0, "down")
        original.add_rate("VGR1", 16.0, "up")
        original.add_rate("JWST", 28000000.0, "down")

        data = original.to_dict()
        restored = SpacecraftRates.from_dict(data)

        assert restored.up_rates == original.up_rates
        assert restored.down_rates == original.down_rates
