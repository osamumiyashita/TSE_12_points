#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import Largest CSV from Single ZIP File
単一ZIPファイルから最大CSVをインポート

This script:
1. Extracts a single ZIP file
2. Finds the largest CSV (main financial data)
3. Imports it to PostgreSQL with proper column mapping

Created: 2025-10-26
"""

import os
import sys
import io
import zipfile
import pandas as pd
import psycopg2
from pathlib import Path
from datetime import datetime
import re

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Directories
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
ZIP_DIR = BASE_DIR / "edinet_downloads" / "zip"
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

# Column mapping from Japanese CSV to database
COLUMN_MAPPING = {
    '要素ID': 'element_id',
    '項目名': 'element_name_jp',
    'コンテキストID': 'context_ref',
    '相対年度': 'period_label_jp',
    '連結・個別': 'consolidation_type',
    '期間・時点': 'period_type',
    'ユニットID': 'unit_ref',
    '単位': 'unit_type',
    '値': 'value'
}

def extract_info_from_filename(filename: str) -> dict:
    """Extract company info from filename"""
    # Pattern: {securities_code}_{edinet_code}_yuho_{year}-{month}.zip
    pattern = r"(\d+)_([A-Z]\d+)_yuho_(\d{4})-(\d{2})\.zip"
    match = re.match(pattern, filename)

    if match:
        return {
            "securities_code": match.group(1),
            "edinet_code": match.group(2),
            "fiscal_year": int(match.group(3)),
            "fiscal_month": int(match.group(4)),
            "fiscal_year_end": f"{match.group(3)}-{match.group(4):0>2}-01"
        }
    return {}

def process_single_zip(zip_path: Path):
    """Process a single ZIP file and import to database"""

    print("=" * 80)
    print(f"Processing: {zip_path.name}")
    print("=" * 80)

    # Extract company info from filename
    file_info = extract_info_from_filename(zip_path.name)
    print(f"\n📊 Company Info:")
    print(f"  - EDINET Code: {file_info.get('edinet_code', 'Unknown')}")
    print(f"  - Securities Code: {file_info.get('securities_code', 'Unknown')}")
    print(f"  - Fiscal Year End: {file_info.get('fiscal_year_end', 'Unknown')}")

    # Step 1: Extract ZIP
    extract_dir = UNZIP_DIR / zip_path.stem
    extract_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n📁 Extracting to: {extract_dir.name}")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)

    # Step 2: Find largest CSV
    csv_files = list(extract_dir.glob("**/*.csv"))
    if not csv_files:
        print("❌ No CSV files found")
        return

    largest_csv = max(csv_files, key=lambda f: f.stat().st_size)
    print(f"📄 Using largest CSV: {largest_csv.name}")
    print(f"   Size: {largest_csv.stat().st_size / 1024:.2f} KB")

    # Step 3: Read CSV with proper encoding
    df = pd.read_csv(largest_csv, encoding='utf-16', sep='\t', low_memory=False)
    print(f"\n📊 Data loaded: {len(df)} rows")

    # Step 4: Prepare data for database
    print("\n🔄 Preparing data for import...")

    # Rename columns to match database
    df_import = pd.DataFrame()
    for csv_col, db_col in COLUMN_MAPPING.items():
        if csv_col in df.columns:
            df_import[db_col] = df[csv_col]
            print(f"  ✓ Mapped: {csv_col} -> {db_col}")

    # Add company info
    df_import['edinet_code'] = file_info.get('edinet_code', '')
    df_import['securities_code'] = file_info.get('securities_code', '')
    df_import['fiscal_year_end'] = file_info.get('fiscal_year_end')
    df_import['submission_date'] = datetime.now().date()

    # Clean data
    df_import = df_import.where(pd.notnull(df_import), None)

    # Step 5: Import to database
    print("\n💾 Importing to database...")

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Ensure company exists in edinet_master
        cursor.execute("""
            INSERT INTO edinet_master (edinet_code, securities_code)
            VALUES (%s, %s)
            ON CONFLICT (edinet_code) DO
            UPDATE SET securities_code = EXCLUDED.securities_code
            WHERE edinet_master.securities_code IS NULL
        """, (file_info.get('edinet_code'), file_info.get('securities_code')))

        # Import financial data
        imported = 0
        skipped = 0

        for _, row in df_import.iterrows():
            try:
                cursor.execute("""
                    INSERT INTO financial_reports (
                        edinet_code, securities_code, fiscal_year_end,
                        submission_date, element_id, element_name_jp,
                        period_type, period_label_jp, context_ref,
                        unit_ref, unit_type, value
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    row['edinet_code'],
                    row['securities_code'],
                    row['fiscal_year_end'],
                    row['submission_date'],
                    str(row.get('element_id', ''))[:500],
                    str(row.get('element_name_jp', ''))[:500],
                    str(row.get('period_type', ''))[:100],
                    str(row.get('period_label_jp', ''))[:200],
                    str(row.get('context_ref', ''))[:200],
                    str(row.get('unit_ref', ''))[:100],
                    str(row.get('unit_type', ''))[:50],
                    str(row.get('value', ''))
                ))
                imported += 1

                # Show progress
                if imported % 100 == 0:
                    print(f"  Imported {imported} records...")

            except Exception as e:
                skipped += 1

        # Record in import_history
        cursor.execute("""
            INSERT INTO import_history (
                file_name, import_type, edinet_code, securities_code,
                fiscal_year_end, records_imported, status, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            zip_path.name,
            'securities_report',
            file_info.get('edinet_code'),
            file_info.get('securities_code'),
            file_info.get('fiscal_year_end'),
            imported,
            'success',
            'import_largest_csv'
        ))

        conn.commit()
        cursor.close()
        conn.close()

        print(f"\n✅ SUCCESS!")
        print(f"  - Imported: {imported} records")
        print(f"  - Skipped: {skipped} records")

        return imported

    except Exception as e:
        print(f"\n❌ Database error: {e}")
        return 0

def main():
    """Process a single test file"""

    print("=" * 80)
    print("EDINET Single ZIP Import Test")
    print("=" * 80)

    # Get first ZIP file for testing
    zip_files = list(ZIP_DIR.glob("*.zip"))
    if not zip_files:
        print("No ZIP files found!")
        return

    test_file = zip_files[0]
    print(f"\n🧪 Testing with: {test_file.name}")

    records = process_single_zip(test_file)

    if records > 0:
        print("\n" + "=" * 80)
        print("✅ Import Successful!")
        print("=" * 80)
        print(f"\nYou can now:")
        print("1. Check pgAdmin to see the imported data")
        print("2. Query: SELECT * FROM financial_reports WHERE edinet_code = '{test_file.name.split('_')[1]}' LIMIT 10;")
        print("3. Run full import for all ZIP files if this looks good")
    else:
        print("\n⚠️ No records imported. Check the error messages above.")

if __name__ == "__main__":
    main()