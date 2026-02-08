"""Tests for format_rate utility function."""

import pytest
from dsn_chronicle.display.formatting import format_rate


class TestFormatRate:
    """Tests for format_rate function."""

    def test_bytes_per_second(self):
        """Test formatting rates under 1000 b/s."""
        assert format_rate(100.0) == "100.00 b/s"
        assert format_rate(1.5) == "1.50 b/s"
        assert format_rate(999.99) == "999.99 b/s"

    def test_kilobits_per_second(self):
        """Test formatting rates in kb/s range."""
        assert format_rate(1000.0) == "1.00 kb/s"
        assert format_rate(1500.0) == "1.50 kb/s"
        assert format_rate(999999.0) == "1000.00 kb/s"

    def test_megabits_per_second(self):
        """Test formatting rates in Mb/s range."""
        assert format_rate(1000000.0) == "1.00 Mb/s"
        assert format_rate(28000000.0) == "28.00 Mb/s"
        assert format_rate(1500000.0) == "1.50 Mb/s"

    def test_zero(self):
        """Test formatting zero rate."""
        assert format_rate(0.0) == "0.00 b/s"

    def test_very_small(self):
        """Test formatting very small rates."""
        assert format_rate(0.01) == "0.01 b/s"

    def test_boundary_kb(self):
        """Test boundary between b/s and kb/s."""
        assert format_rate(999.0) == "999.00 b/s"
        assert format_rate(1000.0) == "1.00 kb/s"

    def test_boundary_mb(self):
        """Test boundary between kb/s and Mb/s."""
        assert format_rate(999999.0) == "1000.00 kb/s"
        assert format_rate(1000000.0) == "1.00 Mb/s"
