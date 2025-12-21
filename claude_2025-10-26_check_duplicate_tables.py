#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check for duplicate/similar tables between public and edinet schemas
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
    print("CHECKING FOR DUPLICATE/SIMILAR TABLES BETWEEN SCHEMAS")
    print("=" * 80)
    print()

    # 1. Get all tables from public schema
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    public_tables = [row[0] for row in cursor.fetchall()]

    # 2. Get all tables from edinet schema
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'edinet'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    edinet_tables = [row[0] for row in cursor.fetchall()]

    print("📊 TABLE OVERVIEW:")
    print("-" * 60)
    print(f"Tables in 'public' schema: {len(public_tables)}")
    print(f"Tables in 'edinet' schema: {len(edinet_tables)}")
    print()

    # 3. Show all tables in each schema with row counts
    print("📋 PUBLIC SCHEMA TABLES:")
    print("-" * 60)
    public_data = []
    for table in public_tables:
        cursor.execute(f"SELECT COUNT(*) FROM public.{table}")
        count = cursor.fetchone()[0]

        # Get column count
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = %s
        """, (table,))
        col_count = cursor.fetchone()[0]

        public_data.append([table, f"{count:,}", col_count])

    print(tabulate(
        public_data,
        headers=["Table Name", "Row Count", "Column Count"],
        tablefmt="grid"
    ))
    print()

    print("📋 EDINET SCHEMA TABLES:")
    print("-" * 60)
    edinet_data = []
    for table in edinet_tables:
        cursor.execute(f"SELECT COUNT(*) FROM edinet.{table}")
        count = cursor.fetchone()[0]

        # Get column count
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_schema = 'edinet' AND table_name = %s
        """, (table,))
        col_count = cursor.fetchone()[0]

        edinet_data.append([table, f"{count:,}", col_count])

    print(tabulate(
        edinet_data,
        headers=["Table Name", "Row Count", "Column Count"],
        tablefmt="grid"
    ))
    print()

    # 4. Check for exact name matches
    print("🔍 TABLES WITH SAME NAMES IN BOTH SCHEMAS:")
    print("-" * 60)
    duplicate_names = set(public_tables) & set(edinet_tables)
    if duplicate_names:
        for table_name in duplicate_names:
            print(f"  ⚠️ '{table_name}' exists in both schemas")

            # Compare structures
            cursor.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position
            """, (table_name,))
            public_cols = cursor.fetchall()

            cursor.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'edinet' AND table_name = %s
                ORDER BY ordinal_position
            """, (table_name,))
            edinet_cols = cursor.fetchall()

            if public_cols == edinet_cols:
                print(f"     ✓ Same structure ({len(public_cols)} columns)")
            else:
                print(f"     ✗ Different structure - public: {len(public_cols)} cols, edinet: {len(edinet_cols)} cols")
    else:
        print("  ✓ No tables with identical names found")
    print()

    # 5. Check for similar table purposes
    print("🔄 POTENTIALLY SIMILAR TABLES (by naming pattern):")
    print("-" * 60)

    # Financial data tables
    financial_tables = []
    for schema, tables in [('public', public_tables), ('edinet', edinet_tables)]:
        for table in tables:
            if 'financial' in table.lower():
                cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table}")
                count = cursor.fetchone()[0]
                financial_tables.append([schema, table, f"{count:,}"])

    if financial_tables:
        print("\n  Financial-related tables:")
        print(tabulate(
            financial_tables,
            headers=["Schema", "Table Name", "Row Count"],
            tablefmt="simple"
        ))

    # Company tables
    company_tables = []
    for schema, tables in [('public', public_tables), ('edinet', edinet_tables)]:
        for table in tables:
            if 'company' in table.lower() or 'companies' in table.lower():
                cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table}")
                count = cursor.fetchone()[0]
                company_tables.append([schema, table, f"{count:,}"])

    if company_tables:
        print("\n  Company-related tables:")
        print(tabulate(
            company_tables,
            headers=["Schema", "Table Name", "Row Count"],
            tablefmt="simple"
        ))

    # Import/log tables
    import_tables = []
    for schema, tables in [('public', public_tables), ('edinet', edinet_tables)]:
        for table in tables:
            if 'import' in table.lower() or 'log' in table.lower():
                cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table}")
                count = cursor.fetchone()[0]
                import_tables.append([schema, table, f"{count:,}"])

    if import_tables:
        print("\n  Import/Log-related tables:")
        print(tabulate(
            import_tables,
            headers=["Schema", "Table Name", "Row Count"],
            tablefmt="simple"
        ))

    print()

    # 6. Show column comparison for key similar tables
    print("📊 DETAILED COMPARISON OF SIMILAR TABLES:")
    print("-" * 60)

    # Compare financial_reports vs financial_data
    print("\n1. public.financial_reports vs edinet.financial_data")
    print("   " + "-" * 50)

    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'financial_reports'
        ORDER BY ordinal_position
    """)
    public_fr_cols = [row[0] for row in cursor.fetchall()]

    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'edinet' AND table_name = 'financial_data'
        ORDER BY ordinal_position
    """)
    edinet_fd_cols = [row[0] for row in cursor.fetchall()]

    # Find common columns
    common_cols = set(public_fr_cols) & set(edinet_fd_cols)
    public_only = set(public_fr_cols) - set(edinet_fd_cols)
    edinet_only = set(edinet_fd_cols) - set(public_fr_cols)

    print(f"   Common columns: {len(common_cols)}")
    if common_cols:
        print(f"     {', '.join(sorted(list(common_cols))[:5])}...")

    print(f"   Only in public.financial_reports: {len(public_only)}")
    if public_only:
        print(f"     {', '.join(sorted(list(public_only))[:5])}...")

    print(f"   Only in edinet.financial_data: {len(edinet_only)}")
    if edinet_only:
        print(f"     {', '.join(sorted(list(edinet_only))[:5])}...")

    # Compare import tables
    print("\n2. public.import_history vs edinet.import_log")
    print("   " + "-" * 50)

    if 'import_history' in public_tables and 'import_log' in edinet_tables:
        cursor.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'import_history'
            ORDER BY ordinal_position
        """)
        public_ih_cols = [row[0] for row in cursor.fetchall()]

        cursor.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'edinet' AND table_name = 'import_log'
            ORDER BY ordinal_position
        """)
        edinet_il_cols = [row[0] for row in cursor.fetchall()]

        common_cols = set(public_ih_cols) & set(edinet_il_cols)

        print(f"   public.import_history: {len(public_ih_cols)} columns")
        print(f"   edinet.import_log: {len(edinet_il_cols)} columns")
        print(f"   Common columns: {len(common_cols)}")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ DUPLICATE TABLE CHECK COMPLETE")
    print("=" * 80)

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()