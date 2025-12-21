#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check edinet.companies vs public.edinet_master and remove redundant table
"""

import psycopg2
import sys
import io
from tabulate import tabulate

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
    print("CHECKING COMPANIES TABLE VS EDINET_MASTER")
    print("=" * 80)
    print()

    # 1. Check edinet.companies structure and data
    print("📋 EDINET.COMPANIES TABLE:")
    print("-" * 60)

    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'edinet' AND table_name = 'companies'
        ORDER BY ordinal_position
    """)

    companies_columns = cursor.fetchall()
    print("Columns:")
    for col_name, data_type in companies_columns:
        print(f"  {col_name}: {data_type}")

    cursor.execute("SELECT COUNT(*) FROM edinet.companies")
    companies_count = cursor.fetchone()[0]
    print(f"\nTotal records: {companies_count}")

    # Sample data from companies
    cursor.execute("""
        SELECT company_code, company_name, securities_code
        FROM edinet.companies
        LIMIT 5
    """)
    companies_sample = cursor.fetchall()

    print("\nSample data:")
    for row in companies_sample:
        print(f"  {row[0]}: {row[1]} (Securities: {row[2]})")

    print()

    # 2. Check public.edinet_master structure
    print("📋 PUBLIC.EDINET_MASTER TABLE:")
    print("-" * 60)

    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'edinet_master'
        ORDER BY ordinal_position
        LIMIT 10
    """)

    master_columns = cursor.fetchall()
    print("Key columns:")
    for col_name, data_type in master_columns:
        print(f"  {col_name}: {data_type}")

    cursor.execute("SELECT COUNT(*) FROM public.edinet_master")
    master_count = cursor.fetchone()[0]
    print(f"\nTotal records: {master_count}")

    print()

    # 3. Check if all companies in edinet.companies exist in edinet_master
    print("🔍 CHECKING DATA OVERLAP:")
    print("-" * 60)

    cursor.execute("""
        SELECT COUNT(DISTINCT c.company_code)
        FROM edinet.companies c
        WHERE EXISTS (
            SELECT 1 FROM public.edinet_master em
            WHERE em.edinet_code = c.company_code
        )
    """)
    overlap_count = cursor.fetchone()[0]

    print(f"Companies in edinet.companies that exist in edinet_master: {overlap_count}/{companies_count}")

    # Check if there are any unique companies
    cursor.execute("""
        SELECT c.company_code, c.company_name
        FROM edinet.companies c
        WHERE NOT EXISTS (
            SELECT 1 FROM public.edinet_master em
            WHERE em.edinet_code = c.company_code
        )
        LIMIT 5
    """)
    unique_companies = cursor.fetchall()

    if unique_companies:
        print("\n⚠️ Companies ONLY in edinet.companies (not in master):")
        for code, name in unique_companies:
            print(f"  {code}: {name}")
    else:
        print("\n✅ All companies in edinet.companies exist in edinet_master")

    print()

    # 4. Check foreign key dependencies
    print("🔗 CHECKING DEPENDENCIES:")
    print("-" * 60)

    # Check if financial_data references companies
    cursor.execute("""
        SELECT
            tc.constraint_name,
            tc.table_name,
            kcu.column_name,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
            AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
            AND ccu.table_name = 'companies'
            AND ccu.table_schema = 'edinet'
    """)

    dependencies = cursor.fetchall()

    if dependencies:
        print("⚠️ Foreign key dependencies found:")
        for dep in dependencies:
            print(f"  {dep[1]}.{dep[2]} → {dep[3]}.{dep[4]} (constraint: {dep[0]})")
    else:
        print("✅ No foreign key dependencies on edinet.companies")

    print()

    # 5. Decision and action
    print("=" * 80)
    print("RECOMMENDATION")
    print("=" * 80)
    print()

    if overlap_count == companies_count and not dependencies:
        print("✅ The edinet.companies table is REDUNDANT and can be safely removed")
        print("   - All data exists in public.edinet_master")
        print("   - No foreign key dependencies")
        print()

        response = input("Do you want to DROP the edinet.companies table? (yes/no): ")

        if response.lower() == 'yes':
            print()
            print("🗑️ REMOVING REDUNDANT TABLE:")
            print("-" * 60)

            try:
                cursor.execute("DROP TABLE edinet.companies CASCADE")
                conn.commit()
                print("✅ Table edinet.companies has been dropped successfully")

                # Update any views if needed
                print("\n📋 Checking if any views need updating...")
                cursor.execute("""
                    SELECT viewname
                    FROM pg_views
                    WHERE schemaname = 'edinet'
                """)
                views = cursor.fetchall()

                if views:
                    print(f"Found {len(views)} view(s) in edinet schema:")
                    for view in views:
                        print(f"  - {view[0]}")

            except Exception as e:
                print(f"❌ Error dropping table: {e}")
                conn.rollback()

    else:
        print("⚠️ The edinet.companies table cannot be safely removed")
        if overlap_count < companies_count:
            print(f"   - {companies_count - overlap_count} companies not in edinet_master")
        if dependencies:
            print(f"   - {len(dependencies)} foreign key dependencies exist")
        print("\nRecommendation: Keep the table or migrate data first")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 80)

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()