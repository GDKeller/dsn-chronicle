"""Tests for spacecraft flag functionality."""

import pytest
from collect_rates import get_spacecraft_flag, AGENCY_FLAGS, visible_width, pad_to_width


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

    def test_us_government_non_nasa(self):
        """Test non-NASA US government agencies have US flag."""
        assert AGENCY_FLAGS.get("NOAA") == "🇺🇸"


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

    def test_returns_placeholder_for_unknown_spacecraft(self):
        """Test placeholder flag for unknown spacecraft ID."""
        spacecraft_data = {"VGR1": {"centerOrAgency": "JPL"}}
        assert get_spacecraft_flag("UNKNOWN", spacecraft_data) == "🏳️"

    def test_returns_placeholder_for_unknown_agency(self):
        """Test placeholder flag for spacecraft with unknown agency."""
        spacecraft_data = {"TEST": {"centerOrAgency": "UNKNOWN_AGENCY"}}
        assert get_spacecraft_flag("TEST", spacecraft_data) == "🏳️"

    def test_returns_placeholder_for_missing_agency_field(self):
        """Test placeholder flag when centerOrAgency field is missing."""
        spacecraft_data = {"TEST": {"friendlyName": "Test Spacecraft"}}
        assert get_spacecraft_flag("TEST", spacecraft_data) == "🏳️"

    def test_returns_placeholder_for_empty_data(self):
        """Test placeholder flag when spacecraft_data is empty."""
        assert get_spacecraft_flag("VGR1", {}) == "🏳️"

    def test_jaxa_spacecraft(self):
        """Test JAXA spacecraft get Japanese flag."""
        spacecraft_data = {
            "PLC": {"centerOrAgency": "JAXA"},
            "HYB2": {"centerOrAgency": "JAXA"},
        }
        assert get_spacecraft_flag("PLC", spacecraft_data) == "🇯🇵"
        assert get_spacecraft_flag("HYB2", spacecraft_data) == "🇯🇵"

    def test_text_flag_mode(self):
        """Test bracketed country codes instead of emoji flags."""
        spacecraft_data = {
            "VGR1": {"centerOrAgency": "JPL"},
            "JUICE": {"centerOrAgency": "ESA"},
            "PLC": {"centerOrAgency": "JAXA"},
        }
        assert get_spacecraft_flag("VGR1", spacecraft_data, use_text=True) == "[US]"
        assert get_spacecraft_flag("JUICE", spacecraft_data, use_text=True) == "[EU]"
        assert get_spacecraft_flag("PLC", spacecraft_data, use_text=True) == "[JP]"
        assert get_spacecraft_flag("UNKNOWN", spacecraft_data, use_text=True) == "[??]"


class TestVisibleWidth:
    """Tests for visible_width function."""

    def test_ascii_string(self):
        """Test width of plain ASCII string."""
        assert visible_width("hello") == 5

    def test_string_with_ansi_codes(self):
        """Test ANSI codes don't count toward width."""
        text = "\033[31mred\033[0m"
        assert visible_width(text) == 3

    def test_flag_emoji_width(self):
        """Test flag emoji width (regional indicators)."""
        # Flag emojis are composed of 2 regional indicator symbols
        # wcwidth treats them as 2 columns total
        assert visible_width("🇺🇸") >= 1  # At least visible

    def test_placeholder_flag_width(self):
        """Test placeholder flag has consistent width."""
        assert visible_width("🏳️") >= 1

    def test_mixed_content(self):
        """Test string with text and emoji."""
        # The exact width depends on wcwidth's handling
        width = visible_width("🇺🇸 VGR1")
        assert width >= 5  # At minimum "VGR1" + space


class TestPadToWidth:
    """Tests for pad_to_width function."""

    def test_pad_short_string(self):
        """Test padding a short string."""
        result = pad_to_width("hi", 5)
        assert visible_width(result) == 5
        assert result == "hi   "

    def test_no_pad_long_string(self):
        """Test no padding when string is long enough."""
        result = pad_to_width("hello", 3)
        assert result == "hello"

    def test_pad_with_ansi(self):
        """Test padding string with ANSI codes."""
        text = "\033[31mhi\033[0m"
        result = pad_to_width(text, 5)
        assert visible_width(result) == 5
