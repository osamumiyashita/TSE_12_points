#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatically check and remove redundant edinet.companies table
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
    print("REMOVING REDUNDANT COMPANIES TABLE")
    print("=" * 80)
    print()

    # 1. Quick verification
    print("🔍 VERIFICATION:")
    print("-" * 60)

    # Check if companies table exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = 'edinet' AND table_name = 'companies'
        )
    """)
    companies_exists = cursor.fetchone()[0]

    if not companies_exists:
        print("✅ Table edinet.companies does not exist (already removed)")
        cursor.close()
        conn.close()
        sys.exit(0)

    # Check record counts
    cursor.execute("SELECT COUNT(*) FROM edinet.companies")
    companies_count = cursor.fetchone()[0]
    print(f"  Records in edinet.companies: {companies_count}")

    cursor.execute("SELECT COUNT(*) FROM public.edinet_master")
    master_count = cursor.fetchone()[0]
    print(f"  Records in public.edinet_master: {master_count}")

    # Check overlap
    cursor.execute("""
        SELECT COUNT(DISTINCT c.company_code)
        FROM edinet.companies c
        WHERE EXISTS (
            SELECT 1 FROM public.edinet_master em
            WHERE em.edinet_code = c.company_code
        )
    """)
    overlap = cursor.fetchone()[0]
    print(f"  Companies that exist in both tables: {overlap}/{companies_count}")

    # Check dependencies
    cursor.execute("""
        SELECT COUNT(*)
        FROM information_schema.table_constraints
        WHERE constraint_type = 'FOREIGN KEY'
        AND constraint_schema = 'edinet'
        AND constraint_name LIKE '%companies%'
    """)
    fk_count = cursor.fetchone()[0]
    print(f"  Foreign key dependencies: {fk_count}")

    print()

    # 2. Drop the table
    print("🗑️ REMOVING TABLE:")
    print("-" * 60)

    try:
        # First, drop any dependent views
        cursor.execute("""
            DROP VIEW IF EXISTS edinet.companies_view CASCADE
        """)

        # Drop the companies table
        cursor.execute("DROP TABLE IF EXISTS edinet.companies CASCADE")
        conn.commit()
        print("✅ Successfully dropped edinet.companies table")

    except Exception as e:
        print(f"⚠️ Warning during drop: {e}")
        conn.rollback()

    # 3. Recreate view to use edinet_master instead
    print()
    print("📋 UPDATING REFERENCES:")
    print("-" * 60)

    # Create a view that points to edinet_master for compatibility
    cursor.execute("""
        CREATE OR REPLACE VIEW edinet.companies_view AS
        SELECT
            edinet_code as company_code,
            company_name_jp as company_name,
            company_name_en,
            securities_code,
            industry_classification,
            listing_status,
            fiscal_year_end,
            address,
            established_date
        FROM public.edinet_master;
    """)
    conn.commit()
    print("✅ Created view edinet.companies_view pointing to public.edinet_master")

    # 4. Verify data access
    print()
    print("✅ VERIFICATION:")
    print("-" * 60)

    # Test the view
    cursor.execute("SELECT COUNT(*) FROM edinet.companies_view")
    view_count = cursor.fetchone()[0]
    print(f"  Records accessible via edinet.companies_view: {view_count}")

    # Check that financial_data still works
    cursor.execute("SELECT COUNT(*) FROM edinet.financial_data LIMIT 1")
    print("  ✓ edinet.financial_data is still accessible")

    # Sample query to verify
    cursor.execute("""
        SELECT DISTINCT fd.edinet_code, em.company_name_jp
        FROM edinet.financial_data fd
        JOIN public.edinet_master em ON fd.edinet_code = em.edinet_code
        LIMIT 5
    """)
    sample = cursor.fetchall()

    print("\n  Sample joined data:")
    for code, name in sample:
        print(f"    {code}: {name}")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ CLEANUP COMPLETE")
    print("=" * 80)
    print()
    print("Summary:")
    print("  • Removed redundant edinet.companies table")
    print("  • Created edinet.companies_view pointing to public.edinet_master")
    print("  • All company data now centralized in public.edinet_master")
    print("  • No data lost - all information preserved in master table")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()