import json
import os
import glob
import shutil
from datetime import datetime


# Config
data_dir = './data'


def get_timestamp():
    """Return current timestamp for backup filenames."""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def backup_file(filepath):
    """Backup a file by renaming it with a timestamp suffix."""
    if os.path.exists(filepath):
        timestamp = get_timestamp()
        base, ext = os.path.splitext(filepath)
        backup_path = f"{base}_backup_{timestamp}{ext}"
        shutil.move(filepath, backup_path)
        print(f"  Backed up: {filepath} → {backup_path}")
        return backup_path
    return None


def strip_newline(text):
    """Replace newlines with spaces and clean up extra whitespace."""
    if not text:
        return ''
    # Replace newlines with spaces
    result = text.replace('\n', ' ')
    # Collapse multiple spaces into one
    while '  ' in result:
        result = result.replace('  ', ' ')
    return result.strip()


def list_available_jsons():
    """List extracted JSON files in the data directory."""
    jsons = glob.glob(f'{data_dir}/mission_pdf-to-json_*.json')
    # Exclude backup files
    jsons = [j for j in jsons if '_backup_' not in j]
    if jsons:
        print("\nAvailable extracted JSON files:")
        for i, json_file in enumerate(jsons, 1):
            print(f"  {i}. {os.path.basename(json_file)}")
    else:
        print("\nNo extracted JSON files found. Run spacecraft_extract.py first.")
    return jsons


def prompt_for_json():
    """Prompt user for JSON file to process."""
    jsons = list_available_jsons()
    if not jsons:
        return None

    print("\nEnter the JSON filename (or number from list above):")
    user_input = input("> ").strip()

    # Check if user entered a number
    if user_input.isdigit():
        idx = int(user_input) - 1
        if 0 <= idx < len(jsons):
            return jsons[idx]
        else:
            print("Invalid selection.")
            return None

    # User entered a filename
    json_path = user_input
    if not json_path.startswith(data_dir):
        json_path = f'{data_dir}/{json_path}'

    if not os.path.exists(json_path):
        print(f"File not found: {json_path}")
        return None

    return json_path


def detect_format(data):
    """
    Detect PDF format based on header row or data patterns.
    Returns: 'mission_contact_list' or 'current_mission_set' or None
    """
    for row in data:
        col0 = row.get('0', '')

        # Mission Contact List format - check for header keywords
        if 'Mission Acronym' in col0 or 'Mission Manager/Director' in col0:
            return 'mission_contact_list'
        if row.get('1') == 'Mission Acronym':
            return 'mission_contact_list'

        # Current Mission Set format
        if col0 == 'S/C Abbrev':
            return 'current_mission_set'

    return None


def process_current_mission_set(data):
    """
    Process Current Mission Set format.
    Columns: S/C Abbrev, Name, Lead Center, Type, Launch Date, Future Critical Event, End Mission Date
    """
    spacecraft_all = []
    spacecraft_names = {}

    for index, row in enumerate(data):
        # Skip header row
        if row.get('0') == 'S/C Abbrev':
            continue

        # Skip empty rows
        if row.get('0') == '' and row.get('2') == '':
            continue

        abbrev = strip_newline(row.get('0', ''))
        friendly_name = strip_newline(row.get('1', ''))

        if not abbrev:
            abbrev = f'unknown{index}'

        entry = {
            'abbrev': abbrev,
            'friendlyName': friendly_name,
            'leadCenter': strip_newline(row.get('2', '')),
            'type': strip_newline(row.get('3', '')),
            'launchDate': strip_newline(row.get('4', '')),
            'futureCriticalEvent': strip_newline(row.get('5', '')),
            'endMissionDate': strip_newline(row.get('6', ''))
        }

        spacecraft_all.append(entry)
        if friendly_name:
            spacecraft_names[abbrev] = friendly_name

    return spacecraft_all, spacecraft_names


def process_mission_contact_list(data):
    """
    Process Mission Contact List format.
    Columns: Missions, Mission Acronym, Center or Agency, MIM, Mission Manager, Program Exec, NOPE, NOA, Level, PDSE, Schedule Team, Scheduler, Reference
    """
    spacecraft_all = []
    spacecraft_names = {}

    # Section headers to skip
    section_headers = [
        'FLIGHT PROJECTS',
        'LAUNCH SERVICES',
        'SERVICE PROJECTS',
        'OTHER COVERAGE',
        'OTHER PROJECTS',
    ]

    for index, row in enumerate(data):
        col0 = row.get('0', '')

        # Skip header rows (malformed headers have multiple column names in col0)
        if 'Mission Acronym' in col0 or 'Mission Manager/Director' in col0:
            continue
        if row.get('1') == 'Mission Acronym':
            continue

        # Skip section headers
        if col0 in section_headers:
            continue

        # Skip empty rows
        friendly_name = strip_newline(col0)
        abbrev = strip_newline(row.get('1', ''))

        if not friendly_name and not abbrev:
            continue

        # Skip if no acronym (likely a continuation or section row)
        if not abbrev:
            continue

        entry = {
            'abbrev': abbrev,
            'friendlyName': friendly_name,
            'centerOrAgency': strip_newline(row.get('2', '')),
            'mim': strip_newline(row.get('3', '')),
            'missionManager': strip_newline(row.get('4', '')),
            'programExec': strip_newline(row.get('5', '')),
            'nope': strip_newline(row.get('6', '')),
            'noa': strip_newline(row.get('7', '')),
            'level': strip_newline(row.get('8', '')),
            'pdse': strip_newline(row.get('9', '')),
            'scheduleTeam': strip_newline(row.get('10', '')),
            'scheduler': strip_newline(row.get('11', '')),
            'reference': strip_newline(row.get('12', ''))
        }

        spacecraft_all.append(entry)
        if friendly_name:
            spacecraft_names[abbrev] = friendly_name

    return spacecraft_all, spacecraft_names


# Main execution
json_path = prompt_for_json()
if not json_path:
    print("Exiting.")
    exit(1)

print(f"\nProcessing: {json_path}")

# Load JSON
with open(json_path) as f:
    data = json.load(f)

print(f"Loaded {len(data)} rows")

# Detect format
pdf_format = detect_format(data)
if not pdf_format:
    print("Error: Could not detect PDF format. Check the JSON structure.")
    exit(1)

print(f"Detected format: {pdf_format}")

# Process based on format
if pdf_format == 'current_mission_set':
    spacecraft_all, spacecraft_names = process_current_mission_set(data)
else:
    spacecraft_all, spacecraft_names = process_mission_contact_list(data)

print(f"Extracted {len(spacecraft_names)} spacecraft")

# Backup existing output files
print("\nChecking for existing files to backup...")
backup_file(f'{data_dir}/spacecraft.json')
backup_file(f'{data_dir}/spacecraftNames.json')

# Save outputs
with open(f'{data_dir}/spacecraft.json', 'w', encoding='utf-8') as f:
    json.dump(spacecraft_all, f, ensure_ascii=False, indent=4)

with open(f'{data_dir}/spacecraftNames.json', 'w', encoding='utf-8') as f:
    json.dump(spacecraft_names, f, ensure_ascii=False, indent=4)

print(f"\nSaved: {data_dir}/spacecraft.json ({len(spacecraft_all)} entries)")
print(f"Saved: {data_dir}/spacecraftNames.json ({len(spacecraft_names)} entries)")
