#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create and populate edinet.target_companies table
Only companies in this table will be downloaded and tracked

Created: 2025-10-26
"""

import os
import sys
import io
import psycopg2
import csv
from pathlib import Path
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

# Paths
CODE_CSV = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code.csv")


def create_target_companies_table(cursor):
    """Create the target_companies table"""
    print("Creating edinet.target_companies table...")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS edinet.target_companies (
            id SERIAL PRIMARY KEY,
            securities_code VARCHAR(10) UNIQUE NOT NULL,
            edinet_code VARCHAR(10),
            company_name VARCHAR(255),
            last_download_date DATE,
            needs_update BOOLEAN DEFAULT TRUE,
            active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_target_companies_sec_code
            ON edinet.target_companies(securities_code);
        CREATE INDEX IF NOT EXISTS idx_target_companies_edinet_code
            ON edinet.target_companies(edinet_code);
        CREATE INDEX IF NOT EXISTS idx_target_companies_needs_update
            ON edinet.target_companies(needs_update);
    """)

    print("✓ Table created")


def load_securities_codes():
    """Load securities codes from code.csv"""
    print(f"\nReading securities codes from {CODE_CSV}...")

    codes = []
    with open(CODE_CSV, 'r', encoding='utf-8') as f:
        for line in f:
            code = line.strip()
            if code:  # Skip empty lines
                codes.append(code)

    print(f"✓ Loaded {len(codes)} securities codes")
    return codes


def populate_target_companies(cursor, codes):
    """Populate target_companies table with securities codes"""
    print(f"\nInserting {len(codes)} companies into target_companies table...")

    # Insert codes
    insert_count = 0
    for code in codes:
        try:
            cursor.execute("""
                INSERT INTO edinet.target_companies (securities_code)
                VALUES (%s)
                ON CONFLICT (securities_code) DO NOTHING
            """, (code,))
            if cursor.rowcount > 0:
                insert_count += 1
        except Exception as e:
            print(f"  Error inserting {code}: {e}")

    print(f"✓ Inserted {insert_count} new companies")
    return insert_count


def map_edinet_codes(cursor):
    """Map securities codes to EDINET codes using public.edinet_master"""
    print("\nMapping securities codes to EDINET codes...")

    # Check if public.edinet_master exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name = 'edinet_master'
        )
    """)

    if not cursor.fetchone()[0]:
        print("  ! public.edinet_master table not found - skipping EDINET code mapping")
        return 0

    # Map securities codes to EDINET codes
    cursor.execute("""
        UPDATE edinet.target_companies tc
        SET edinet_code = em.edinet_code,
            company_name = em.company_name_jp,
            updated_at = CURRENT_TIMESTAMP
        FROM public.edinet_master em
        WHERE tc.securities_code = em.securities_code
        AND tc.edinet_code IS NULL
    """)

    mapped_count = cursor.rowcount
    print(f"✓ Mapped {mapped_count} securities codes to EDINET codes")

    # Show summary
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            COUNT(edinet_code) as mapped,
            COUNT(*) - COUNT(edinet_code) as unmapped
        FROM edinet.target_companies
    """)

    total, mapped, unmapped = cursor.fetchone()
    print(f"\nSummary:")
    print(f"  Total target companies: {total}")
    print(f"  Mapped (have EDINET code): {mapped}")
    print(f"  Unmapped (no EDINET code): {unmapped}")

    return mapped_count


def main():
    """Main execution"""
    print("=" * 80)
    print("Create and Populate Target Companies Table")
    print("=" * 80)
    print()

    # Connect to database
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = True
    cursor = conn.cursor()
    print("✓ Connected")

    # Create table
    create_target_companies_table(cursor)

    # Load codes from CSV
    codes = load_securities_codes()

    # Populate table
    populate_target_companies(cursor, codes)

    # Map EDINET codes
    map_edinet_codes(cursor)

    # Close connection
    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✓ Target Companies Table Ready")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Sync system will only download reports for these companies")
    print("  2. Each company's last download date will be tracked")
    print("  3. Only companies with data >1 year old will be updated")


if __name__ == "__main__":
    main()
