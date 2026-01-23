import glob
import xml.etree.ElementTree as ET
import json

limit_files = False
file_limit = 200000

def get_up_signal_data_rates(xml_files):
    spacecraft_data_rates = {}
    total_files = len(xml_files)
    parsed_files = 0

    for file in xml_files:
        if limit_files:
            if parsed_files >= file_limit:
                break  # Stop after processing 20,000 files

        try:
            tree = ET.parse(file)
            root = tree.getroot()

            for dish in root.findall('.//dish'):
                for up_signal in dish.findall('upSignal'):
                    spacecraft = up_signal.get('spacecraft')
                    data_rate = up_signal.get('dataRate')

                    if data_rate:  # Skip empty data_rate values
                        if spacecraft not in spacecraft_data_rates:
                            spacecraft_data_rates[spacecraft] = set()

                        spacecraft_data_rates[spacecraft].add(data_rate)
        except Exception as e:
            print(f"Error processing file {file}: {e}")

        parsed_files += 1
        if parsed_files % 1000 == 0:
            print(f"Processed {parsed_files}/{total_files} files...")

    # Convert sets to lists for the final output
    for spacecraft in spacecraft_data_rates:
        spacecraft_data_rates[spacecraft] = list(spacecraft_data_rates[spacecraft])

    return spacecraft_data_rates

# Replace with the path to your XML files
xml_files = glob.glob('xml_archive/*.xml')

# Limit the files for testing
if limit_files:
    xml_files = xml_files[:20000]

# Get the up signal data rates
result = get_up_signal_data_rates(xml_files)

# Save the result to a JSON file
with open('xml_archive.json', 'w') as json_file:
    json.dump(result, json_file, indent=4)

print("Processing and saving to JSON complete.")

# Provided JSON data
reference_data = {
        "ACE": "Advanced Composition Explorer",
        "PLC": "Akatsuki",
        "ARGO": "ArgoMoon",
        "BIOS": "BioSentinel",
        "CHDR": "Chandra Xray Observatory",
        "CH2": "Chandrayaan 2",
        "CUE3": "CU Earth Escape Explorer",
        "CuSP": "CubeSat-Observation of Solar Particles",
        "DART": "DART",
        "unknown10": "Dragonfly",
        "DSCO": "Deep Space Climate Observatory",
        "EMM": "Emirates Mars Mission",
        "EQUL": "EQUilibriUm Lunar-Earth Spacecraft",
        "EURC": "Europa Clipper",
        "RSP": "ExoMars Rover",
        "GAIA": "Gaia",
        "GTL": "Geotail",
        "HYB2": "Hayabusa 2",
        "EM1": "Artemis 1",
        "EM2": "Artemis 2",
        "EM3": "Artemis 3",
        "NSYT": "InSight",
        "JWST": "James Webb Space Telescope",
        "JNO": "Juno",
        "KPLO": "Korea Pathfinder Lunar Orbiter",
        "LICI": "LICIA Cube",
        "LND1": "Lunar Node 1",
        "LUCY": "Lucy",
        "LFL": "Lunar Flashlight",
        "HMAP": "Lunar Hydrogen Mapper",
        "LRO": "Lunar Reconnaissance Orbiter",
        "MMS1": "Magnetospheric MultiScale Formation Flyer 1",
        "MMS2": "Magnetospheric MultiScale Formation Flyer 2",
        "MMS3": "Magnetospheric MultiScale Formation Flyer 3",
        "MMS4": "Magnetospheric MultiScale Formation Flyer 4",
        "M01O": "Mars Odyssey",
        "M20": "Mars 2020",
        "MVN": "MAVEN",
        "MEX": "Mars Express",
        "MOM": "Mars Orbiter",
        "MRO": "Mars Reconnaissance Orbiter",
        "MSL": "Curiosity",
        "MLI": "Morehead Lunar Ice Cube",
        "NEAS": "Near Earth Asteroid Scout",
        "NHPC": "New Horizons",
        "ORX": "OSIRIS REx",
        "OMOT": "OMOTENASHI",
        "PSYC": "Psyche",
        "SOHO": "Solar and Heliospheric Observatory",
        "SPP": "Parker Solar Probe",
        "STA": "STEREO A",
        "TESS": "Transiting Exoplanet Survey Satellite",
        "TGO": "ExoMars Trace Gas Orbiter",
        "THB": "THEMIS B",
        "THC": "THEMIS C",
        "TM": "TeamMiles",
        "VGR1": "Voyager 1",
        "VGR2": "Voyager 2",
        "WIND": "Wind",
        "XMM": "XMM Newton",
        "ATOT": "Advanced Tracking and Observational Techniques",
        "EGS": "EVN and Global Sevices",
        "GBRA": "Ground Based Radio Astronomy",
        "GSSR": "Goldstone Solar System Radar",
        "GVRT": "Goldstone Apple Valley Radio Telescope",
        "SGP": "Space Geodesy Program",
}

# Load the keys from the parsed data
parsed_keys = set(result.keys())

# Get the keys from the reference data
reference_keys = set(reference_data.keys())

# Identify new keys that don't have parsed rates
new_keys_without_parsed_rates = reference_keys - parsed_keys

# Print the new keys without parsed rates
print("New keys without parsed rates:")
for key in new_keys_without_parsed_rates:
    print(key)
