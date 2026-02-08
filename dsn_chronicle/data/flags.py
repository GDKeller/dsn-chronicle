"""Spacecraft flag lookup based on agency/country mapping."""

from dsn_chronicle.data.loaders import load_agencies_data, load_countries_data


def get_spacecraft_flag(spacecraft_id: str, spacecraft_data: dict[str, dict], use_text: bool = False, max_flags: int = 3) -> str:
    """Get flag(s) for a spacecraft based on its agency/agencies.

    Args:
        spacecraft_id: The spacecraft callsign
        spacecraft_data: Dict mapping callsigns to spacecraft info
        use_text: If True, return bracketed country code instead of emoji
        max_flags: Maximum number of flags to display for collaborations

    Returns:
        Flag emoji(s) or bracketed text code(s) like [US][JP] (without trailing space)
    """
    agencies_map = load_agencies_data()
    countries = load_countries_data()
    unknown = countries.get("unknown", {"emoji": "\U0001f3f3\ufe0f", "text": "[??]"})

    if spacecraft_id not in spacecraft_data:
        return unknown["text"] if use_text else unknown["emoji"]

    sc_info = spacecraft_data[spacecraft_id]

    # Get agencies list (support both old and new schema)
    agencies_list = sc_info.get("agencies", [])
    if not agencies_list:
        # Fallback to old schema
        agency = sc_info.get("agency", "") or sc_info.get("centerOrAgency", "")
        agencies_list = [agency] if agency else []

    if not agencies_list:
        return unknown["text"] if use_text else unknown["emoji"]

    # Collect unique country codes (preserve order, deduplicate)
    seen_countries = []
    for agency in agencies_list:
        agency_info = agencies_map.get(agency, {})
        country_code = agency_info.get("country", "") if isinstance(agency_info, dict) else agency_info
        if country_code and country_code not in seen_countries:
            seen_countries.append(country_code)

    if not seen_countries:
        return unknown["text"] if use_text else unknown["emoji"]

    # Limit to max_flags and build output
    seen_countries = seen_countries[:max_flags]
    flags = []
    for country_code in seen_countries:
        country_info = countries.get(country_code, unknown)
        flags.append(country_info["text"] if use_text else country_info["emoji"])

    return "".join(flags)
