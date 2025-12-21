#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Update last_download_date in target_companies from import_log
Created: 2025-10-26
"""

import os
import sys
import io
import psycopg2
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

def main():
    """Update last_download_date from import_log"""
    print("=" * 80)
    print("Update Last Download Dates from Import Log")
    print("=" * 80)
    print()

    # Connect to database
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("✓ Connected")
    print()

    # Update last_download_date from import_log
    print("Updating last_download_date for each company...")
    cursor.execute("""
        UPDATE edinet.target_companies tc
        SET last_download_date = subq.last_date,
            updated_at = CURRENT_TIMESTAMP
        FROM (
            SELECT
                company_code,
                MAX(DATE(completed_at)) as last_date
            FROM edinet.import_log
            WHERE import_status = 'success'
            AND company_code IS NOT NULL
            GROUP BY company_code
        ) subq
        WHERE tc.edinet_code = subq.company_code
    """)

    updated_count = cursor.rowcount
    conn.commit()

    print(f"✓ Updated {updated_count} companies with last download dates")
    print()

    # Show summary
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            COUNT(last_download_date) as with_date,
            COUNT(*) - COUNT(last_download_date) as without_date
        FROM edinet.target_companies
    """)

    total, with_date, without_date = cursor.fetchone()
    print("Summary:")
    print(f"  Total companies: {total}")
    print(f"  With download date: {with_date}")
    print(f"  Never downloaded: {without_date}")
    print()

    # Show sample of companies with dates
    cursor.execute("""
        SELECT securities_code, company_name, last_download_date
        FROM edinet.target_companies
        WHERE last_download_date IS NOT NULL
        ORDER BY last_download_date DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    if rows:
        print("Recent downloads (sample):")
        for sec_code, name, date in rows:
            name_str = name[:30] if name else "N/A"
            print(f"  {sec_code}: {name_str:<30} → {date}")

    # Close connection
    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✓ Last Download Dates Updated")
    print("=" * 80)


if __name__ == "__main__":
    main()
