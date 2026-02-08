"""Tests for XML parsing functions."""

import pytest
from datetime import datetime, timezone
from dsn_chronicle.client.parser import (
    parse_xml_content,
    parse_xml_timeseries,
    extract_data_signals,
)
from dsn_chronicle.core.models import SpacecraftRates, TimeSeriesObservation
import defusedxml.ElementTree as ET


class TestExtractDataSignals:
    """Tests for extract_data_signals helper function."""

    def test_extract_down_signals(self):
        """Test extracting downlink data signals."""
        xml = b"""
        <dish name="DSS-14">
            <downSignal spacecraft="VGR1" signalType="data" dataRate="160.0"/>
            <downSignal spacecraft="VGR1" signalType="carrier" dataRate="0"/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "down"))

        assert len(signals) == 1
        assert signals[0] == ("VGR1", 160.0)

    def test_extract_up_signals(self):
        """Test extracting uplink data signals."""
        xml = b"""
        <dish name="DSS-14">
            <upSignal spacecraft="VGR1" signalType="data" dataRate="16.0"/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "up"))

        assert len(signals) == 1
        assert signals[0] == ("VGR1", 16.0)

    def test_filter_non_data_signals(self):
        """Test that non-data signals are filtered out."""
        xml = b"""
        <dish name="DSS-14">
            <downSignal spacecraft="VGR1" signalType="carrier" dataRate="100.0"/>
            <downSignal spacecraft="VGR1" signalType="ranging" dataRate="50.0"/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "down"))

        assert len(signals) == 0

    def test_filter_zero_rate(self):
        """Test that zero rates are filtered out."""
        xml = b"""
        <dish name="DSS-14">
            <downSignal spacecraft="VGR1" signalType="data" dataRate="0"/>
            <downSignal spacecraft="VGR1" signalType="data" dataRate="0.0"/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "down"))

        assert len(signals) == 0

    def test_filter_invalid_rate(self):
        """Test that invalid rates are filtered out."""
        xml = b"""
        <dish name="DSS-14">
            <downSignal spacecraft="VGR1" signalType="data" dataRate="not_a_number"/>
            <downSignal spacecraft="VGR1" signalType="data" dataRate=""/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "down"))

        assert len(signals) == 0

    def test_filter_missing_spacecraft(self):
        """Test that signals without spacecraft are filtered out."""
        xml = b"""
        <dish name="DSS-14">
            <downSignal signalType="data" dataRate="160.0"/>
        </dish>
        """
        dish = ET.fromstring(xml)
        signals = list(extract_data_signals(dish, "down"))

        assert len(signals) == 0


class TestParseXmlContent:
    """Tests for parse_xml_content function."""

    def test_parse_valid_xml(self, sample_xml):
        """Test parsing valid XML content."""
        rates = parse_xml_content(sample_xml)

        assert isinstance(rates, SpacecraftRates)
        assert "VGR1" in rates.down_rates
        assert "VGR1" in rates.up_rates
        assert "JWST" in rates.down_rates
        assert "VGR2" in rates.down_rates

    def test_parse_extracts_correct_rates(self, sample_xml):
        """Test that correct rates are extracted."""
        rates = parse_xml_content(sample_xml)

        assert 160.0 in rates.down_rates["VGR1"]
        assert 16.0 in rates.up_rates["VGR1"]
        assert 28000000.0 in rates.down_rates["JWST"]

    def test_parse_empty_xml(self, empty_xml):
        """Test parsing XML with no dishes."""
        rates = parse_xml_content(empty_xml)

        assert len(rates.up_rates) == 0
        assert len(rates.down_rates) == 0

    def test_parse_malformed_xml(self, malformed_xml):
        """Test parsing malformed XML returns empty rates."""
        rates = parse_xml_content(malformed_xml)

        # Should not crash, returns empty or partial results
        assert isinstance(rates, SpacecraftRates)


class TestParseXmlTimeseries:
    """Tests for parse_xml_timeseries function."""

    def test_parse_valid_xml(self, sample_xml):
        """Test parsing valid XML for timeseries."""
        observations = parse_xml_timeseries(sample_xml)

        assert isinstance(observations, list)
        assert len(observations) > 0
        assert all(isinstance(o, TimeSeriesObservation) for o in observations)

    def test_observations_have_timestamp(self, sample_xml):
        """Test that observations have correct timestamps."""
        observations = parse_xml_timeseries(sample_xml)

        for obs in observations:
            assert obs.timestamp is not None
            assert isinstance(obs.timestamp, datetime)
            assert obs.timestamp.tzinfo == timezone.utc

    def test_observations_have_correct_data(self, sample_xml):
        """Test that observations have correct spacecraft and rate data."""
        observations = parse_xml_timeseries(sample_xml)

        # Find VGR1 downlink observation
        vgr1_down = [o for o in observations if o.spacecraft == "VGR1" and o.direction == "down"]
        assert len(vgr1_down) == 1
        assert vgr1_down[0].rate == 160.0
        assert vgr1_down[0].signal_type == "data"

    def test_parse_empty_xml(self, empty_xml):
        """Test parsing XML with no dishes returns empty list."""
        observations = parse_xml_timeseries(empty_xml)

        assert observations == []

    def test_parse_malformed_xml(self, malformed_xml):
        """Test parsing malformed XML returns empty list."""
        observations = parse_xml_timeseries(malformed_xml)

        assert observations == []
