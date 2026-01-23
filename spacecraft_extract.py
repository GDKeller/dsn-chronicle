import os
import camelot
import json
from datetime import datetime
import shutil
import glob


# Config
mission_set_dir = './data/mission_set'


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


def get_pdf_identifier(pdf_path):
    """Extract identifier from PDF filename (without extension)."""
    basename = os.path.basename(pdf_path)
    name_without_ext = os.path.splitext(basename)[0]
    return name_without_ext


def backup_existing_outputs(pdf_id):
    """Backup all existing output files before processing."""
    print("\nChecking for existing files to backup...")

    combined_output = f'./data/mission_pdf-to-json_{pdf_id}.json'

    # Backup combined JSON output
    backup_file(combined_output)

    # Backup individual page JSONs in mission_set directory
    if os.path.exists(mission_set_dir):
        for f in glob.glob(os.path.join(mission_set_dir, f'{pdf_id}_*.json')):
            backup_file(f)

    print()


def list_available_pdfs():
    """List PDF files in the data directory."""
    pdfs = glob.glob('./data/*.pdf')
    if pdfs:
        print("\nAvailable PDFs in data/ folder:")
        for i, pdf in enumerate(pdfs, 1):
            print(f"  {i}. {os.path.basename(pdf)}")
    return pdfs


def prompt_for_pdf():
    """Prompt user for PDF filename."""
    pdfs = list_available_pdfs()

    print("\nEnter the PDF filename (or number from list above):")
    user_input = input("> ").strip()

    # Check if user entered a number
    if user_input.isdigit():
        idx = int(user_input) - 1
        if 0 <= idx < len(pdfs):
            return pdfs[idx]
        else:
            print("Invalid selection.")
            return None

    # User entered a filename
    pdf_path = user_input
    if not pdf_path.startswith('./data/'):
        pdf_path = f'./data/{pdf_path}'

    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return None

    return pdf_path


# Prompt user for PDF file
pdf_path = prompt_for_pdf()
if not pdf_path:
    print("Exiting.")
    exit(1)

# Get identifier from PDF filename
pdf_id = get_pdf_identifier(pdf_path)
combined_output = f'./data/mission_pdf-to-json_{pdf_id}.json'

print(f"\nUsing PDF: {pdf_path}")
print(f"Output ID: {pdf_id}")

# Backup existing outputs before processing
backup_existing_outputs(pdf_id)

# Ensure mission_set directory exists
os.makedirs(mission_set_dir, exist_ok=True)

# declare empty dictionary
dictCombined = []


# Load PDF
print("Extracting tables from PDF...")
table = camelot.read_pdf(pdf_path, pages='all')

for index, page in enumerate(table):
    output_file = os.path.join(mission_set_dir, f'{pdf_id}_{index}.json')
    page.to_json(output_file)
    print(f"  Exported table {index + 1}/{len(table)}")


# Combine all exported page JSONs (excluding backups)
for f in sorted(glob.glob(os.path.join(mission_set_dir, f'{pdf_id}_[0-9]*.json'))):
    # Skip backup files
    if '_backup_' in f:
        continue

    with open(f) as file:
        data = json.load(file)
        dictCombined.extend(data)



# Export as nicely formatted JSON
with open(combined_output, 'w', encoding='utf-8') as f:
    json.dump(dictCombined, f, ensure_ascii=False, indent=4)

print(f"\nPDF saved as JSON: {combined_output}")
print(f"Extracted {len(table)} tables, {len(dictCombined)} total rows.")