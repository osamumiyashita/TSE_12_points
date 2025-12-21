#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import the remaining 4 companies that have folders but no import data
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

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

# The 4 companies to import
COMPANIES_TO_IMPORT = [
    ('E00196', '1899_E00196_yuho_2025-03'),
    ('E02569', '1948_E02569_yuho_2025-06'),
    ('E24558', '1417_E24558_yuho_2025-06'),
    ('E25648', '2117_E25648_yuho_2025-06')
]


def find_largest_csv(company_folder: Path):
    """Find the largest CSV file in XBRL_TO_CSV subdirectory"""
    xbrl_folder = company_folder / "XBRL_TO_CSV"
    if not xbrl_folder.exists():
        return None

    csv_files = list(xbrl_folder.glob("jpcrp*.csv"))
    if not csv_files:
        return None

    largest = max(csv_files, key=lambda f: f.stat().st_size)
    return largest


def extract_dates_from_filename(filename: str):
    """Extract fiscal_year_end and submission_date from filename"""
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
    """Map CSV columns to financial_data table columns"""
    df.columns = ['element_id', 'element_name_jp', 'period_type', 'period_label_jp',
                  'context_ref', 'unit_ref', 'unit_type', 'decimals', 'value'][:len(df.columns)]

    df['edinet_code'] = edinet_code
    df['company_name_jp'] = company_name
    df['source_file'] = source_file
    df['period_label'] = df['period_label_jp']
    df['unit_label'] = df['unit_type']
    df['fiscal_year_end'] = pd.to_datetime(fiscal_year_end_str) if fiscal_year_end_str else None
    df['submission_date'] = pd.to_datetime(submission_date_str) if submission_date_str else datetime.now()

    if fiscal_year_end_str:
        df['fiscal_year'] = int(fiscal_year_end_str.split('-')[0])
    else:
        df['fiscal_year'] = None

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
    df['import_timestamp'] = datetime.now()
    df['last_updated'] = datetime.now()
    df['data_category'] = None
    df['data_subcategory'] = None
    df['period_start_date'] = None

    return df


def import_csv_to_financial_data(cursor, conn, df):
    """Import dataframe to edinet.financial_data table"""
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

    conn.commit()
    return imported, errors


def main():
    print("=" * 80)
    print("Importing Remaining 4 Companies")
    print("=" * 80)
    print()

    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    cursor = conn.cursor()

    total_imported = 0
    success_count = 0

    for i, (edinet_code, folder_name) in enumerate(COMPANIES_TO_IMPORT, 1):
        print(f"[{i}/4] {edinet_code} - Folder: {folder_name}")

        # Get company info
        cursor.execute("""
            SELECT securities_code, company_name
            FROM edinet.target_companies
            WHERE edinet_code = %s
        """, (edinet_code,))

        result = cursor.fetchone()
        if not result:
            print(f"  ✗ Not found in database")
            continue

        sec_code, company_name = result
        print(f"  Company: {sec_code} - {company_name}")

        # Find folder
        company_folder = UNZIP_DIR / folder_name
        if not company_folder.exists():
            print(f"  ✗ Folder not found")
            continue

        # Find largest CSV
        largest_csv = find_largest_csv(company_folder)
        if not largest_csv:
            print(f"  ✗ No CSV files found")
            continue

        print(f"  CSV: {largest_csv.name}")

        # Read CSV
        df, encoding = read_csv_with_encoding(largest_csv)
        if df is None:
            print(f"  ✗ Failed to read CSV")
            continue

        print(f"  ✓ Read {len(df)} rows (encoding: {encoding})")

        # Extract dates
        fiscal_year_end, submission_date = extract_dates_from_filename(largest_csv.name)

        # Map to financial_data schema
        try:
            df_mapped = map_csv_to_financial_data(
                df, edinet_code, company_name, largest_csv.name,
                fiscal_year_end, submission_date
            )

            # Import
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
                conn.rollback()

        except Exception as e:
            print(f"  ✗ Error: {e}")
            conn.rollback()

        print()

    print("=" * 80)
    print("Summary")
    print("=" * 80)
    print(f"Successfully imported: {success_count}/4")
    print(f"Total records imported: {total_imported:,}")
    print("=" * 80)

    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
