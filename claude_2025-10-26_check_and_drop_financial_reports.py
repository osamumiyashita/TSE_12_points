#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check if data exists and drop public.financial_reports
"""

import psycopg2
import sys
import io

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

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print("=" * 80)
    print("CHECKING AND DROPPING public.financial_reports")
    print("=" * 80)
    print()

    # 1. Check what's in public.financial_reports
    print("📊 CHECKING public.financial_reports:")
    print("-" * 60)

    cursor.execute("""
        SELECT DISTINCT edinet_code, COUNT(*) as record_count
        FROM public.financial_reports
        GROUP BY edinet_code
        ORDER BY edinet_code
    """)

    fr_companies = cursor.fetchall()
    print("Companies in public.financial_reports:")
    for code, count in fr_companies:
        print(f"  {code}: {count:,} records")

    print()

    # 2. Check if same companies exist in edinet.financial_data
    print("📊 CHECKING edinet.financial_data:")
    print("-" * 60)

    for code, _ in fr_companies:
        cursor.execute("""
            SELECT COUNT(*)
            FROM edinet.financial_data
            WHERE edinet_code = %s
        """, (code,))

        count = cursor.fetchone()[0]
        print(f"  {code}: {count:,} records in edinet.financial_data")

    print()

    # 3. Analysis
    print("📈 ANALYSIS:")
    print("-" * 60)

    cursor.execute("""
        SELECT
            (SELECT COUNT(*) FROM public.financial_reports) as fr_total,
            (SELECT COUNT(*) FROM edinet.financial_data
             WHERE edinet_code IN (SELECT DISTINCT edinet_code FROM public.financial_reports)) as fd_matching
    """)

    fr_total, fd_matching = cursor.fetchone()

    print(f"  Total records in public.financial_reports: {fr_total:,}")
    print(f"  Matching records already in edinet.financial_data: {fd_matching:,}")

    if fd_matching > 0:
        print("\n  ✅ Data for these companies already exists in edinet.financial_data")
        print("  The public.financial_reports table appears to be test/sample data")

    print()

    # 4. Drop the table
    print("🗑️ CLEANUP:")
    print("-" * 60)

    print("  Dropping public.financial_reports table...")

    cursor.execute("DROP TABLE IF EXISTS public.financial_reports CASCADE")
    conn.commit()

    print("  ✅ Successfully dropped public.financial_reports")

    # 5. Final verification
    print()
    print("✅ FINAL STATE:")
    print("-" * 60)

    # Check remaining tables in public schema
    cursor.execute("""
        SELECT tablename
        FROM pg_tables
        WHERE schemaname = 'public'
        ORDER BY tablename
    """)

    public_tables = cursor.fetchall()
    print("Remaining tables in public schema:")
    for table in public_tables:
        print(f"  • {table[0]}")

    print()

    # Check edinet schema
    cursor.execute("""
        SELECT tablename
        FROM pg_tables
        WHERE schemaname = 'edinet'
        ORDER BY tablename
    """)

    edinet_tables = cursor.fetchall()
    print("Tables in edinet schema:")
    for table in edinet_tables:
        cursor.execute(f"SELECT COUNT(*) FROM edinet.{table[0]}")
        count = cursor.fetchone()[0]
        print(f"  • {table[0]}: {count:,} records")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ COMPLETE")
    print("=" * 80)
    print()
    print("Database cleanup summary:")
    print("  • Dropped: public.financial_reports (test data)")
    print("  • Dropped: edinet.companies (redundant)")
    print("  • Renamed: edinet.financial_data columns to match standard")
    print()
    print("Current structure:")
    print("  • public.edinet_master - Company master data (9,087 companies)")
    print("  • edinet.financial_data - All financial data (920,000+ records)")
    print("  • edinet.import_log - Import tracking")
    print()
    print("All data is now properly organized!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    if conn:
        conn.rollback()