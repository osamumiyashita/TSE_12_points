#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rename columns in edinet.financial_data to match public.financial_reports naming convention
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

def get_column_mapping():
    """Define the column mapping from current names to new names"""

    # Mapping based on matching the public.financial_reports schema
    column_mapping = {
        # Current name in edinet.financial_data -> New name to match financial_reports
        'company_code': 'edinet_code',
        'company_name': 'company_name_jp',
        'element_label': 'element_name_jp',
        'context_label': 'period_label_jp',
        'context_id': 'context_ref',
        'unit_label': 'unit_type',
        'unit_type': 'unit_ref',
        'value_text': 'value',
        'period_end_date': 'fiscal_year_end',
        'filing_date': 'submission_date',
    }

    return column_mapping

def rename_columns():
    """Execute the column renaming"""

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("=" * 80)
        print("RENAMING COLUMNS IN edinet.financial_data")
        print("=" * 80)
        print()

        # Get current columns
        cursor.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'edinet' AND table_name = 'financial_data'
            ORDER BY ordinal_position
        """)
        current_columns = cursor.fetchall()

        print("📋 CURRENT COLUMNS IN edinet.financial_data:")
        print("-" * 60)
        for col_name, data_type in current_columns[:10]:  # Show first 10
            print(f"  {col_name}: {data_type}")
        print()

        # Get the mapping
        column_mapping = get_column_mapping()

        print("🔄 COLUMN RENAMING PLAN:")
        print("-" * 60)

        rename_statements = []
        for old_name, new_name in column_mapping.items():
            # Check if old column exists
            exists = any(col[0] == old_name for col in current_columns)

            if exists:
                # Check if new column already exists
                new_exists = any(col[0] == new_name for col in current_columns)

                if not new_exists:
                    print(f"  ✓ {old_name} → {new_name}")
                    rename_statements.append(f"ALTER TABLE edinet.financial_data RENAME COLUMN {old_name} TO {new_name}")
                else:
                    print(f"  ⚠️ {old_name} → {new_name} (SKIPPED: {new_name} already exists)")
            else:
                print(f"  ⚠️ {old_name} → {new_name} (SKIPPED: {old_name} not found)")

        print()

        if rename_statements:
            print(f"Found {len(rename_statements)} columns to rename.")
            response = input("Do you want to proceed with renaming? (yes/no): ")

            if response.lower() == 'yes':
                print()
                print("🔧 EXECUTING RENAME OPERATIONS:")
                print("-" * 60)

                for stmt in rename_statements:
                    try:
                        cursor.execute(stmt)
                        print(f"  ✓ Executed: {stmt}")
                    except Exception as e:
                        print(f"  ❌ Failed: {stmt}")
                        print(f"     Error: {e}")
                        conn.rollback()
                        continue

                conn.commit()
                print()
                print("✅ Column renaming completed successfully!")

                # Show new structure
                print()
                print("📋 NEW COLUMNS IN edinet.financial_data:")
                print("-" * 60)

                cursor.execute("""
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_schema = 'edinet' AND table_name = 'financial_data'
                    ORDER BY ordinal_position
                """)
                new_columns = cursor.fetchall()

                for col_name, data_type in new_columns[:15]:  # Show first 15
                    print(f"  {col_name}: {data_type}")

                # Compare with financial_reports
                print()
                print("📊 COMPARISON WITH public.financial_reports:")
                print("-" * 60)

                cursor.execute("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public' AND table_name = 'financial_reports'
                    ORDER BY ordinal_position
                """)
                fr_columns = [row[0] for row in cursor.fetchall()]

                cursor.execute("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'edinet' AND table_name = 'financial_data'
                    ORDER BY ordinal_position
                """)
                fd_columns = [row[0] for row in cursor.fetchall()]

                common = set(fr_columns) & set(fd_columns)
                print(f"  Common columns now: {len(common)}")
                if common:
                    print(f"    {', '.join(sorted(list(common))[:10])}...")

            else:
                print("Operation cancelled by user.")
        else:
            print("No columns need to be renamed.")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

def create_view_for_compatibility():
    """Create a view that matches exactly the public.financial_reports structure"""

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print()
        print("=" * 80)
        print("CREATING COMPATIBILITY VIEW")
        print("=" * 80)
        print()

        # Create a view that mimics financial_reports structure
        create_view_sql = """
        CREATE OR REPLACE VIEW edinet.financial_reports_view AS
        SELECT
            id,
            edinet_code,
            CAST(NULL AS VARCHAR(20)) as securities_code,
            fiscal_year_end,
            submission_date,
            element_id,
            element_name_jp,
            context_ref,
            period_label_jp,
            CAST(NULL AS TEXT) as consolidation_type,
            period_type,
            unit_ref,
            unit_type,
            value,
            value_numeric,
            value_decimal as decimal_value,
            fiscal_year,
            CAST(NULL AS TEXT) as note,
            CURRENT_TIMESTAMP as created_at
        FROM edinet.financial_data;
        """

        cursor.execute(create_view_sql)
        conn.commit()

        print("✅ Created view: edinet.financial_reports_view")
        print("   This view presents edinet.financial_data in the same format as public.financial_reports")

        # Test the view
        cursor.execute("SELECT COUNT(*) FROM edinet.financial_reports_view")
        count = cursor.fetchone()[0]
        print(f"   View contains {count:,} records")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Error creating view: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("This script will rename columns in edinet.financial_data")
    print("to match the naming convention in public.financial_reports")
    print()

    rename_columns()

    # Also create a compatibility view
    create_view_response = input("\nDo you also want to create a compatibility view? (yes/no): ")
    if create_view_response.lower() == 'yes':
        create_view_for_compatibility()