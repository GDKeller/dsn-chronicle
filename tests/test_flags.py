"""Tests for spacecraft flag functionality and display utilities."""

import pytest
from dsn_chronicle.data.flags import get_spacecraft_flag
from dsn_chronicle.display.formatting import visible_width, pad_to_width
from dsn_chronicle.core.config import BOX_CHARS
from dsn_chronicle.data.loaders import load_agencies_data, load_countries_data


class TestAgencyFlags:
    """Tests for agency flag mapping via JSON data files."""

    def test_nasa_centers_have_us_country_code(self):
        """Test that all NASA centers map to US country code."""
        agencies = load_agencies_data()
        nasa_centers = ["JPL", "GSFC", "ARC", "APL", "MSFC", "JSC"]
        for center in nasa_centers:
            if center in agencies:
                assert agencies[center].get("country") == "US", f"{center} should map to US"

    def test_international_agencies(self):
        """Test international agency country codes."""
        agencies = load_agencies_data()
        expected = {
            "ESA": "EU",
            "JAXA": "JP",
            "ISRO": "IN",
            "KARI": "KR",
        }
        for agency, expected_country in expected.items():
            if agency in agencies:
                assert agencies[agency].get("country") == expected_country, f"{agency} should map to {expected_country}"

    def test_countries_have_emoji_and_text(self):
        """Test countries data has both emoji and text representations."""
        countries = load_countries_data()
        # Check a few known countries
        assert "US" in countries
        assert "emoji" in countries["US"]
        assert "text" in countries["US"]
        assert countries["US"]["emoji"] == "🇺🇸"
        assert countries["US"]["text"] == "[US]"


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


class TestBoxDrawingChars:
    """Tests for Unicode box drawing characters."""

    def test_unicode_chars_defined(self):
        """Test Unicode light box drawing characters are properly defined."""
        assert "unicode" in BOX_CHARS
        unicode_chars = BOX_CHARS["unicode"]
        assert unicode_chars["horizontal"] == "\u2500"  # ─ LIGHT HORIZONTAL
        assert unicode_chars["vertical"] == "\u2502"    # │ LIGHT VERTICAL
        assert unicode_chars["cross"] == "\u253C"       # ┼ LIGHT CROSS

    def test_ascii_fallback_defined(self):
        """Test ASCII fallback characters are properly defined."""
        assert "ascii" in BOX_CHARS
        ascii_chars = BOX_CHARS["ascii"]
        assert ascii_chars["horizontal"] == "-"
        assert ascii_chars["vertical"] == "|"
        assert ascii_chars["cross"] == "+"

    def test_unicode_chars_width(self):
        """Test Unicode box drawing characters have width 1."""
        unicode_chars = BOX_CHARS["unicode"]
        # Box drawing characters should have width 1
        assert visible_width(unicode_chars["horizontal"]) == 1
        assert visible_width(unicode_chars["vertical"]) == 1
        assert visible_width(unicode_chars["cross"]) == 1

    def test_ascii_chars_width(self):
        """Test ASCII fallback characters have width 1."""
        ascii_chars = BOX_CHARS["ascii"]
        assert visible_width(ascii_chars["horizontal"]) == 1
        assert visible_width(ascii_chars["vertical"]) == 1
        assert visible_width(ascii_chars["cross"]) == 1

    def test_separator_string_consistency(self):
        """Test that separators have consistent width between modes."""
        # When building separator strings, both modes should produce same width
        unicode_sep = f" {BOX_CHARS['unicode']['vertical']} "
        ascii_sep = f" {BOX_CHARS['ascii']['vertical']} "
        assert visible_width(unicode_sep) == visible_width(ascii_sep) == 3
