#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatically rename columns in edinet.financial_data to match public.financial_reports naming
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

def rename_columns_automatically():
    """Automatically rename columns without user interaction"""

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("=" * 80)
        print("AUTO-RENAMING COLUMNS IN edinet.financial_data")
        print("=" * 80)
        print()

        # Define the column mapping
        column_mapping = {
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

        # Get current columns
        cursor.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'edinet' AND table_name = 'financial_data'
        """)
        current_columns = [row[0] for row in cursor.fetchall()]

        print("🔄 EXECUTING COLUMN RENAMES:")
        print("-" * 60)

        success_count = 0
        skip_count = 0
        error_count = 0

        for old_name, new_name in column_mapping.items():
            if old_name in current_columns:
                if new_name not in current_columns:
                    try:
                        alter_sql = f"ALTER TABLE edinet.financial_data RENAME COLUMN {old_name} TO {new_name}"
                        cursor.execute(alter_sql)
                        conn.commit()
                        print(f"  ✓ Renamed: {old_name} → {new_name}")
                        success_count += 1
                    except Exception as e:
                        conn.rollback()
                        print(f"  ❌ Failed: {old_name} → {new_name}")
                        print(f"     Error: {e}")
                        error_count += 1
                else:
                    print(f"  ⏭️ Skipped: {new_name} already exists")
                    skip_count += 1
            else:
                print(f"  ⏭️ Skipped: {old_name} not found")
                skip_count += 1

        print()
        print("📊 SUMMARY:")
        print("-" * 60)
        print(f"  Renamed: {success_count} columns")
        print(f"  Skipped: {skip_count} columns")
        print(f"  Failed: {error_count} columns")

        # Show new column structure
        print()
        print("📋 NEW COLUMN STRUCTURE:")
        print("-" * 60)

        cursor.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'edinet' AND table_name = 'financial_data'
            ORDER BY ordinal_position
            LIMIT 20
        """)

        columns = cursor.fetchall()
        for col_name, data_type in columns:
            print(f"  {col_name}: {data_type}")

        # Create compatibility view
        print()
        print("🔧 CREATING COMPATIBILITY VIEW:")
        print("-" * 60)

        try:
            # Drop view if exists
            cursor.execute("DROP VIEW IF EXISTS edinet.financial_reports_view")

            # Create the view
            create_view_sql = """
            CREATE VIEW edinet.financial_reports_view AS
            SELECT
                id,
                COALESCE(edinet_code, company_code) as edinet_code,
                CAST(NULL AS VARCHAR(20)) as securities_code,
                COALESCE(fiscal_year_end, period_end_date)::date as fiscal_year_end,
                COALESCE(submission_date, filing_date)::date as submission_date,
                element_id,
                COALESCE(element_name_jp, element_label) as element_name_jp,
                COALESCE(context_ref, context_id) as context_ref,
                COALESCE(period_label_jp, context_label) as period_label_jp,
                CAST(NULL AS TEXT) as consolidation_type,
                period_type,
                COALESCE(unit_ref, unit_type) as unit_ref,
                COALESCE(unit_type, unit_label) as unit_type,
                COALESCE(value, value_text) as value,
                value_numeric,
                value_decimal,
                fiscal_year,
                CAST(NULL AS TEXT) as note,
                CURRENT_TIMESTAMP as created_at
            FROM edinet.financial_data;
            """

            cursor.execute(create_view_sql)
            conn.commit()

            # Test the view
            cursor.execute("SELECT COUNT(*) FROM edinet.financial_reports_view")
            count = cursor.fetchone()[0]

            print(f"  ✓ Created view: edinet.financial_reports_view")
            print(f"  ✓ View contains {count:,} records")
            print(f"  ✓ This view presents data in public.financial_reports format")

        except Exception as e:
            print(f"  ❌ Failed to create view: {e}")
            conn.rollback()

        cursor.close()
        conn.close()

        print()
        print("=" * 80)
        print("✅ COLUMN RENAMING COMPLETE")
        print("=" * 80)

    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    rename_columns_automatically()