"""Pytest fixtures for DSN Chronicle tests."""

import pytest
from pathlib import Path


@pytest.fixture
def fixtures_dir():
    """Return path to test fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_xml(fixtures_dir):
    """Load sample DSN XML content."""
    return (fixtures_dir / "sample_dsn.xml").read_bytes()


@pytest.fixture
def malformed_xml(fixtures_dir):
    """Load malformed XML content."""
    return (fixtures_dir / "malformed.xml").read_bytes()


@pytest.fixture
def empty_xml(fixtures_dir):
    """Load empty XML content (no dishes)."""
    return (fixtures_dir / "empty.xml").read_bytes()
