#!/usr/bin/env python3
"""
Extract spacecraft data from NASA Mission Set PDFs.

This script uses Camelot to extract tables from PDF files and outputs
structured JSON data for use by the spacecraft_build.py script.
"""

import os
import re
import camelot
import json
from datetime import datetime
import shutil
import glob


# Config
PDF_SOURCE_DIR = './pipeline/sources'
ARCHIVE_DIR = './pipeline/extractions'
MISSION_SET_DIR = './pipeline/mission_set'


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


def backup_existing_outputs(pdf_id, archive_path):
    """Backup all existing output files before processing."""
    print("\nChecking for existing files to backup...")

    # Backup archive JSON output
    backup_file(archive_path)

    # Backup individual page JSONs in mission_set directory
    if os.path.exists(MISSION_SET_DIR):
        for f in glob.glob(os.path.join(MISSION_SET_DIR, f'{pdf_id}_*.json')):
            backup_file(f)

    print()


def parse_date_from_filename(filename: str) -> str:
    """Extract date from PDF filename and return YYYY-MM format."""
    # Try patterns like "2026-January", "January-2026", "7-2020", "2020-07"
    basename = os.path.basename(filename)

    # Month name patterns
    months = {
        'january': '01', 'february': '02', 'march': '03', 'april': '04',
        'may': '05', 'june': '06', 'july': '07', 'august': '08',
        'september': '09', 'october': '10', 'november': '11', 'december': '12'
    }

    # Try "YYYY-MonthName" or "MonthName-YYYY" or "MonthName_YYYY"
    for month_name, month_num in months.items():
        pattern = rf'(\d{{4}})[_-]?{month_name}|{month_name}[_-]?(\d{{4}})'
        match = re.search(pattern, basename.lower())
        if match:
            year = match.group(1) or match.group(2)
            return f"{year}-{month_num}"

    # Try "M-YYYY" or "YYYY-M" numeric patterns
    match = re.search(r'(\d{1,2})[_-](\d{4})', basename)
    if match:
        month, year = match.groups()
        return f"{year}-{month.zfill(2)}"

    match = re.search(r'(\d{4})[_-](\d{1,2})', basename)
    if match:
        year, month = match.groups()
        return f"{year}-{month.zfill(2)}"

    # Fallback to current date
    return datetime.now().strftime('%Y-%m')


def detect_table_format(header_row: list) -> str:
    """Detect which PDF format based on header row content."""
    header_str = ' '.join(str(cell).lower() for cell in header_row)

    if 's/c abbrev' in header_str or 'spacecraft name' in header_str:
        return 'legacy'  # 2020 format: Abbrev, Name, Center, Type, Launch, etc.
    elif 'mission' in header_str and 'acronym' in header_str:
        return 'contact_list'  # 2026 format: Mission Name, Acronym, Center, MIM, etc.
    else:
        return 'contact_list'  # Default to newer format


def transform_table_data(raw_data: list) -> list:
    """Transform raw Camelot table data to structured records.

    Camelot outputs tables as a list of rows, where each row is a list of cell values.
    The first row is typically the header.
    """
    if not raw_data:
        return []

    # Column mappings for different PDF formats
    CONTACT_LIST_MAPPING = {
        # 2026 format: Mission Contact List
        0: 'mission_name',
        1: 'acronym',
        2: 'center_agency',
        3: 'mim',
        4: 'mission_manager',
        5: 'program_exec_hq',
        6: 'nope',
        7: 'mission_noa',
        8: 'level',
        9: 'dsn_ttc_pdse',
        10: 'schedule_team',
        11: 'scheduler',
        12: 'assignments_sheet',
    }

    LEGACY_MAPPING = {
        # 2020 format: Current Mission Set
        0: 'acronym',
        1: 'mission_name',
        2: 'center_agency',
        3: 'type',
        4: 'launch_date',
        5: 'critical_event',
        6: 'end_date',
    }

    records = []

    for table_data in raw_data:
        if not isinstance(table_data, list) or len(table_data) < 2:
            continue

        # Detect format from header row
        header_row = table_data[0]
        table_format = detect_table_format(header_row)
        column_mapping = LEGACY_MAPPING if table_format == 'legacy' else CONTACT_LIST_MAPPING

        # Process data rows (skip header)
        for row in table_data[1:]:
            if not isinstance(row, list):
                continue

            # Skip section headers like "FLIGHT PROJECTS", "RADIO SCIENCE", etc.
            # These are typically all-caps, multiple words, and span the full row
            first_cell = str(row[0]).strip() if row else ''
            # Only skip if it looks like a section header:
            # - All uppercase
            # - More than one word or common section names
            # - Other cells are mostly empty (spans the row)
            is_section_header = (
                first_cell.isupper() and
                len(first_cell) > 10 and  # Longer than typical acronym
                sum(1 for cell in row[1:] if str(cell).strip()) <= 1  # Most other cells empty
            )
            if is_section_header:
                continue

            record = {}
            for i, cell in enumerate(row):
                if i in column_mapping:
                    value = str(cell).strip() if cell else ''
                    # Clean up newlines from PDF extraction
                    value = value.replace('\n', ' ').strip()
                    if value and value not in ('', 'N/A', 'n/a', 'NA', 'TBD'):
                        record[column_mapping[i]] = value

            # Only include records with an acronym (callsign)
            if record.get('acronym'):
                records.append(record)

    return records


def list_available_pdfs():
    """List PDF files in the source directory."""
    pdfs = glob.glob(os.path.join(PDF_SOURCE_DIR, '*.pdf'))
    if pdfs:
        print(f"\nAvailable PDFs in {PDF_SOURCE_DIR}/:")
        for i, pdf in enumerate(pdfs, 1):
            print(f"  {i}. {os.path.basename(pdf)}")
    else:
        print(f"\nNo PDFs found in {PDF_SOURCE_DIR}/")
    return pdfs


def prompt_for_pdf():
    """Prompt user for PDF filename."""
    pdfs = list_available_pdfs()

    if not pdfs:
        return None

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
    if not pdf_path.startswith(PDF_SOURCE_DIR):
        pdf_path = os.path.join(PDF_SOURCE_DIR, pdf_path)

    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return None

    return pdf_path


def main():
    """Main entry point for PDF extraction."""
    # Prompt user for PDF file
    pdf_path = prompt_for_pdf()
    if not pdf_path:
        print("Exiting.")
        return 1

    # Get identifier from PDF filename
    pdf_id = get_pdf_identifier(pdf_path)

    # Parse date for archive filename
    date_str = parse_date_from_filename(pdf_path)
    archive_output = os.path.join(ARCHIVE_DIR, f'mission_{date_str}.json')

    print(f"\nUsing PDF: {pdf_path}")
    print(f"Output ID: {pdf_id}")
    print(f"Archive output: {archive_output}")

    # Ensure directories exist
    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    os.makedirs(MISSION_SET_DIR, exist_ok=True)

    # Backup existing outputs before processing
    backup_existing_outputs(pdf_id, archive_output)

    # Load PDF and extract tables
    print("\nExtracting tables from PDF...")
    tables = camelot.read_pdf(pdf_path, pages='all')

    raw_data = []
    for index, page in enumerate(tables):
        output_file = os.path.join(MISSION_SET_DIR, f'{pdf_id}_{index}.json')
        page.to_json(output_file)
        print(f"  Exported table {index + 1}/{len(tables)}")

        # Also collect data for transformation
        raw_data.append(page.df.values.tolist())

    # Transform raw table data to structured records
    print("\nTransforming to structured format...")
    records = transform_table_data(raw_data)

    # Export as nicely formatted JSON
    with open(archive_output, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"\nArchive saved: {archive_output}")
    print(f"Extracted {len(tables)} tables, {len(records)} spacecraft records.")

    return 0


if __name__ == "__main__":
    exit(main())