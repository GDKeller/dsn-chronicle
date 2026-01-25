"""Tests for spacecraft flag functionality."""

import pytest
from collect_rates import get_spacecraft_flag, AGENCY_FLAGS


class TestAgencyFlags:
    """Tests for agency flag mapping."""

    def test_nasa_centers_have_us_flag(self):
        """Test that all NASA centers map to US flag."""
        nasa_centers = ["JPL", "GSFC", "ARC", "APL", "MSFC", "JSC"]
        for center in nasa_centers:
            assert AGENCY_FLAGS.get(center) == "🇺🇸", f"{center} should have US flag"

    def test_international_agencies(self):
        """Test international agency flags."""
        assert AGENCY_FLAGS.get("ESA") == "🇪🇺"
        assert AGENCY_FLAGS.get("JAXA") == "🇯🇵"
        assert AGENCY_FLAGS.get("ISRO") == "🇮🇳"
        assert AGENCY_FLAGS.get("KARI") == "🇰🇷"
        assert AGENCY_FLAGS.get("UAE") == "🇦🇪"

    def test_commercial_us_companies(self):
        """Test commercial US companies have US flag."""
        companies = ["Blue Origin", "SpaceX", "Rocket Lab", "Astrobotic"]
        for company in companies:
            assert AGENCY_FLAGS.get(company) == "🇺🇸", f"{company} should have US flag"


class TestGetSpacecraftFlag:
    """Tests for get_spacecraft_flag function."""

    def test_returns_flag_for_known_agency(self):
        """Test flag lookup for spacecraft with known agency."""
        spacecraft_data = {
            "VGR1": {"centerOrAgency": "JPL"},
            "JUICE": {"centerOrAgency": "ESA"},
        }
        assert get_spacecraft_flag("VGR1", spacecraft_data) == "🇺🇸"
        assert get_spacecraft_flag("JUICE", spacecraft_data) == "🇪🇺"

    def test_returns_empty_for_unknown_spacecraft(self):
        """Test empty string for unknown spacecraft ID."""
        spacecraft_data = {"VGR1": {"centerOrAgency": "JPL"}}
        assert get_spacecraft_flag("UNKNOWN", spacecraft_data) == ""

    def test_returns_empty_for_unknown_agency(self):
        """Test empty string for spacecraft with unknown agency."""
        spacecraft_data = {"TEST": {"centerOrAgency": "UNKNOWN_AGENCY"}}
        assert get_spacecraft_flag("TEST", spacecraft_data) == ""

    def test_returns_empty_for_missing_agency_field(self):
        """Test empty string when centerOrAgency field is missing."""
        spacecraft_data = {"TEST": {"friendlyName": "Test Spacecraft"}}
        assert get_spacecraft_flag("TEST", spacecraft_data) == ""

    def test_returns_empty_for_empty_data(self):
        """Test empty string when spacecraft_data is empty."""
        assert get_spacecraft_flag("VGR1", {}) == ""

    def test_jaxa_spacecraft(self):
        """Test JAXA spacecraft get Japanese flag."""
        spacecraft_data = {
            "PLC": {"centerOrAgency": "JAXA"},
            "HYB2": {"centerOrAgency": "JAXA"},
        }
        assert get_spacecraft_flag("PLC", spacecraft_data) == "🇯🇵"
        assert get_spacecraft_flag("HYB2", spacecraft_data) == "🇯🇵"
