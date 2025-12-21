#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CORRECT Importer for Unzipped EDINET Files → edinet.financial_data
Maps CSV columns from unzipped files to EXISTING financial_data table schema
Created: 2025-10-26
"""

import os
import sys
import io
import pandas as pd
import psycopg2
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
load_dotenv()

# Database config
DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

# Directories
BASE_DIR = Path(__file__).parent
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"


def get_companies_needing_import(cursor):
    """Get companies that need import (NULL or old last_download_date)"""
    cursor.execute("""
        SELECT edinet_code, securities_code, company_name
        FROM edinet.target_companies
        WHERE edinet_code IS NOT NULL
        AND (last_download_date IS NULL OR last_download_date < CURRENT_DATE - INTERVAL '365 days')
        ORDER BY edinet_code
    """)
    return cursor.fetchall()


def find_largest_csv(company_folder: Path):
    """Find the largest CSV file (jpcrp*.csv) in company folder or XBRL_TO_CSV subdirectory"""
    if not company_folder.exists():
        return None

    # Check XBRL_TO_CSV subdirectory first
    xbrl_folder = company_folder / "XBRL_TO_CSV"
    if xbrl_folder.exists():
        csv_files = list(xbrl_folder.glob("jpcrp*.csv"))
        if csv_files:
            largest = max(csv_files, key=lambda f: f.stat().st_size)
            return largest

    # Fall back to company folder root
    csv_files = list(company_folder.glob("jpcrp*.csv"))
    if not csv_files:
        return None

    largest = max(csv_files, key=lambda f: f.stat().st_size)
    return largest


def extract_dates_from_filename(filename: str):
    """Extract fiscal_year_end and submission_date from filename"""
    # Pattern: jpcrp030000-asr-001_E00012-000_2025-03-31_01_2025-06-25.csv
    #                                         ^^^^^^^^^^     ^^^^^^^^^^
    #                                         fiscal_end     submission
    date_pattern = r'(\d{4}-\d{2}-\d{2})'
    dates = re.findall(date_pattern, filename)

    fiscal_year_end = dates[0] if len(dates) > 0 else None
    submission_date = dates[1] if len(dates) > 1 else None

    return fiscal_year_end, submission_date


def read_csv_with_encoding(csv_path: Path):
    """Read CSV with proper encoding detection"""
    encodings = ['utf-16', 'utf-16-le', 'utf-8-sig', 'shift-jis', 'cp932', 'utf-8']

    for encoding in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=encoding, sep='\t')
            if len(df.columns) >= 9:
                return df, encoding
        except:
            continue

    return None, None


def map_csv_to_financial_data(df, edinet_code, company_name, source_file, fiscal_year_end_str, submission_date_str):
    """
    Map CSV columns to financial_data table columns

    CSV columns (in order):
    1. element_id
    2. element_name_jp
    3. period_type
    4. period_label_jp
    5. context_ref
    6. unit_ref
    7. unit_type
    8. decimals
    9. value
    """
    # Rename columns to match CSV structure
    df.columns = ['element_id', 'element_name_jp', 'period_type', 'period_label_jp',
                  'context_ref', 'unit_ref', 'unit_type', 'decimals', 'value'][:len(df.columns)]

    # Add metadata columns
    df['edinet_code'] = edinet_code
    df['company_name_jp'] = company_name
    df['source_file'] = source_file

    # Map period_label_jp to period_label
    df['period_label'] = df['period_label_jp']

    # Map unit_type to unit_label
    df['unit_label'] = df['unit_type']

    # Parse dates
    df['fiscal_year_end'] = pd.to_datetime(fiscal_year_end_str) if fiscal_year_end_str else None
    df['submission_date'] = pd.to_datetime(submission_date_str) if submission_date_str else datetime.now()

    # Extract fiscal year
    if fiscal_year_end_str:
        df['fiscal_year'] = int(fiscal_year_end_str.split('-')[0])
    else:
        df['fiscal_year'] = None

    # Convert value to numeric
    def safe_numeric(val):
        try:
            return int(val) if val and val != '－' and val != 'NaN' else None
        except:
            return None

    def safe_decimal(val):
        try:
            return float(val) if val and val != '－' and val != 'NaN' else None
        except:
            return None

    df['value_numeric'] = df['value'].apply(safe_numeric)
    df['value_decimal'] = df['value'].apply(safe_decimal)

    # Set timestamps
    df['import_timestamp'] = datetime.now()
    df['last_updated'] = datetime.now()

    # Set data_category and data_subcategory to None
    df['data_category'] = None
    df['data_subcategory'] = None
    df['period_start_date'] = None

    return df


def import_csv_to_financial_data(cursor, conn, df):
    """Import dataframe to edinet.financial_data table"""

    # Select only columns that exist in financial_data table
    columns = [
        'edinet_code', 'company_name_jp', 'source_file',
        'element_id', 'element_name_jp',
        'context_ref', 'period_label_jp', 'period_type', 'period_label',
        'unit_ref', 'unit_label',
        'value', 'value_numeric', 'value_decimal',
        'fiscal_year', 'period_start_date', 'fiscal_year_end', 'submission_date',
        'data_category', 'data_subcategory',
        'import_timestamp', 'last_updated'
    ]

    imported = 0
    errors = 0

    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT INTO edinet.financial_data (
                    edinet_code, company_name_jp, source_file,
                    element_id, element_name_jp,
                    context_ref, period_label_jp, period_type, period_label,
                    unit_ref, unit_label,
                    value, value_numeric, value_decimal,
                    fiscal_year, period_start_date, fiscal_year_end, submission_date,
                    data_category, data_subcategory,
                    import_timestamp, last_updated
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                row['edinet_code'], row['company_name_jp'], row['source_file'],
                row['element_id'], row['element_name_jp'],
                row['context_ref'], row['period_label_jp'], row['period_type'], row['period_label'],
                row['unit_ref'], row['unit_label'],
                row['value'], row['value_numeric'], row['value_decimal'],
                row['fiscal_year'], row['period_start_date'], row['fiscal_year_end'], row['submission_date'],
                row['data_category'], row['data_subcategory'],
                row['import_timestamp'], row['last_updated']
            ))
            imported += 1
        except Exception as e:
            errors += 1
            # Continue on error

    conn.commit()
    return imported, errors


def main():
    print("=" * 80)
    print("CORRECT Importer: Unzipped Files → edinet.financial_data")
    print("=" * 80)
    print()

    # Connect to database
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    cursor = conn.cursor()
    print("✓ Connected")
    print()

    # Get companies needing import
    print("Finding companies needing import...")
    companies = get_companies_needing_import(cursor)

    if not companies:
        print("No companies need import")
        cursor.close()
        conn.close()
        return

    print(f"✓ Found {len(companies)} companies needing import")
    print()
    print("=" * 80)
    print()

    # Process each company
    total_imported = 0
    success_count = 0
    skip_count = 0

    for i, (edinet_code, sec_code, company_name) in enumerate(companies, 1):
        print(f"[{i}/{len(companies)}] {edinet_code} - {company_name or sec_code}")

        # Find company folder - folders are named like "1301_E00012_yuho_2025-06"
        # Search for any folder containing the EDINET code
        company_folder = None
        for folder in UNZIP_DIR.iterdir():
            if folder.is_dir() and edinet_code in folder.name:
                company_folder = folder
                break

        if not company_folder:
            print(f"  ⊘ Folder not found")
            skip_count += 1
            continue

        # Find largest CSV
        largest_csv = find_largest_csv(company_folder)

        if not largest_csv:
            print(f"  ⊘ No CSV files found")
            skip_count += 1
            continue

        print(f"  CSV: {largest_csv.name}")

        # Read CSV
        df, encoding = read_csv_with_encoding(largest_csv)

        if df is None:
            print(f"  ✗ Failed to read CSV")
            skip_count += 1
            continue

        print(f"  ✓ Read {len(df)} rows (encoding: {encoding})")

        # Extract dates from filename
        fiscal_year_end, submission_date = extract_dates_from_filename(largest_csv.name)

        # Map to financial_data schema
        try:
            df_mapped = map_csv_to_financial_data(
                df, edinet_code, company_name, largest_csv.name,
                fiscal_year_end, submission_date
            )

            # Import to database
            imported, errors = import_csv_to_financial_data(cursor, conn, df_mapped)

            if imported > 0:
                # Update last_download_date
                cursor.execute("""
                    UPDATE edinet.target_companies
                    SET last_download_date = CURRENT_DATE,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE edinet_code = %s
                """, (edinet_code,))

                conn.commit()
                total_imported += imported
                success_count += 1
                print(f"  ✓ Imported {imported} records (errors: {errors})")
            else:
                print(f"  ⊘ No records imported")
                skip_count += 1
                conn.rollback()

        except Exception as e:
            print(f"  ✗ Error: {e}")
            skip_count += 1
            conn.rollback()

        print()

    # Summary
    print("=" * 80)
    print("Import Summary")
    print("=" * 80)
    print(f"Total companies processed: {len(companies)}")
    print(f"Successfully imported: {success_count}")
    print(f"Skipped/Failed: {skip_count}")
    print(f"Total data rows imported: {total_imported:,}")
    print("=" * 80)

    # Close connection
    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
