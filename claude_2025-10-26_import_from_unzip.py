#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import financial data from unzipped files
Only imports companies that haven't been downloaded yet (based on last_download_date)

Workflow:
1. Check target_companies for companies needing import
2. Find largest CSV in each company's unzip folder
3. Import to edinet.financial_data
4. Update last_download_date

Created: 2025-10-26
"""

import os
import sys
import io
import csv
import psycopg2
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Load environment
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
    """Get list of companies that need data import"""
    cursor.execute("""
        SELECT edinet_code, securities_code, company_name
        FROM edinet.target_companies
        WHERE edinet_code IS NOT NULL
        AND (last_download_date IS NULL OR last_download_date < CURRENT_DATE - INTERVAL '365 days')
        ORDER BY edinet_code
    """)

    companies = cursor.fetchall()
    return companies


def find_largest_csv(company_folder: Path):
    """Find the largest CSV file in company folder"""
    if not company_folder.exists():
        return None

    csv_files = list(company_folder.glob("*.csv"))
    if not csv_files:
        return None

    # Return the largest CSV file
    largest = max(csv_files, key=lambda f: f.stat().st_size)
    return largest


def parse_csv_file(csv_path: Path):
    """Parse CSV and extract financial data"""
    data_rows = []

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                # Extract financial elements
                # Look for columns containing financial data
                financial_data = {}

                for key, value in row.items():
                    # Skip empty values
                    if not value or value.strip() == '':
                        continue

                    # Store all non-empty fields
                    financial_data[key] = value

                if financial_data:
                    data_rows.append(financial_data)

        return data_rows

    except Exception as e:
        print(f"    Error parsing CSV: {e}")
        return []


def import_company_data(cursor, edinet_code, csv_path: Path):
    """Import data from CSV to financial_data table"""

    print(f"  Parsing: {csv_path.name}")
    data_rows = parse_csv_file(csv_path)

    if not data_rows:
        print(f"    No data found in CSV")
        return 0

    print(f"    Found {len(data_rows)} rows")

    # Import each row
    imported = 0
    for row in data_rows:
        try:
            # Insert into financial_data
            # Note: Adjust column names based on your actual table schema
            cursor.execute("""
                INSERT INTO edinet.financial_data
                (edinet_code, data_json, imported_at)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
            """, (edinet_code, str(row)))

            imported += 1

        except Exception as e:
            # Skip rows that fail to import
            continue

    print(f"    ✓ Imported {imported} rows")
    return imported


def main():
    """Main execution"""
    print("=" * 80)
    print("Import Financial Data from Unzipped Files")
    print("=" * 80)
    print()

    # Connect to database
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False  # Use transactions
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

        # Find company folder
        company_folder = UNZIP_DIR / edinet_code

        if not company_folder.exists():
            print(f"  ⊘ Folder not found: {company_folder}")
            skip_count += 1
            continue

        # Find largest CSV
        largest_csv = find_largest_csv(company_folder)

        if not largest_csv:
            print(f"  ⊘ No CSV files found")
            skip_count += 1
            continue

        # Import data
        try:
            imported = import_company_data(cursor, edinet_code, largest_csv)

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
                print(f"  ✓ Success")
            else:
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
    print(f"Total data rows imported: {total_imported}")
    print("=" * 80)

    # Close connection
    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
