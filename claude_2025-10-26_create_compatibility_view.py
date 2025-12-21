#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create a compatibility view for edinet.financial_data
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
    print("CREATING COMPATIBILITY VIEW")
    print("=" * 80)
    print()

    # Drop existing view if any
    cursor.execute("DROP VIEW IF EXISTS edinet.financial_reports_view")

    # Create the view with the new column names
    create_view_sql = """
    CREATE VIEW edinet.financial_reports_view AS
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
        unit_label as unit_type,
        value,
        value_numeric,
        value_decimal,
        fiscal_year,
        period_start_date,
        data_category,
        data_subcategory,
        CAST(NULL AS TEXT) as note,
        CURRENT_TIMESTAMP as created_at,
        source_file
    FROM edinet.financial_data;
    """

    cursor.execute(create_view_sql)
    conn.commit()

    print("✅ Created view: edinet.financial_reports_view")

    # Test the view
    cursor.execute("SELECT COUNT(*) FROM edinet.financial_reports_view")
    count = cursor.fetchone()[0]
    print(f"   View contains {count:,} records")

    # Show sample data
    print()
    print("📊 Sample data from the view:")
    print("-" * 60)

    cursor.execute("""
        SELECT
            edinet_code,
            element_name_jp,
            fiscal_year_end,
            value
        FROM edinet.financial_reports_view
        LIMIT 5
    """)

    results = cursor.fetchall()
    for row in results:
        edinet, element, fy_end, val = row
        element_display = element[:40] if element else "NULL"
        value_display = str(val)[:30] if val else "NULL"
        print(f"  {edinet}: {element_display} | {fy_end} | {value_display}")

    print()
    print("📋 View columns match public.financial_reports structure")
    print("   You can now query: SELECT * FROM edinet.financial_reports_view")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ VIEW CREATION COMPLETE")
    print("=" * 80)

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()