"""HTTP client for fetching DSN data from NASA API."""

import urllib.request
from random import randint
from typing import Optional

from dsn_chronicle.core.config import API_URL


def fetch_dsn_data(quiet: bool = False) -> Optional[bytes]:
    """Fetch current DSN data from NASA API."""
    cache_buster = randint(1000000000, 9999999999)
    url = f"{API_URL}?r={cache_buster}"

    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read()
    except Exception as e:
        if not quiet:
            print(f"Fetch error: {e}")
        return None
