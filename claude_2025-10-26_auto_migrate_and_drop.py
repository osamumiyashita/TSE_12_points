#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatically migrate data and drop public.financial_reports
"""

import psycopg2
import sys
import io
from datetime import datetime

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
    print("AUTO-MIGRATING public.financial_reports → edinet.financial_data")
    print("=" * 80)
    print()

    # 1. Check current state
    print("📊 CURRENT STATE:")
    print("-" * 60)

    cursor.execute("SELECT COUNT(*) FROM public.financial_reports")
    fr_count = cursor.fetchone()[0]
    print(f"  Records in public.financial_reports: {fr_count:,}")

    cursor.execute("SELECT COUNT(*) FROM edinet.financial_data")
    fd_count_before = cursor.fetchone()[0]
    print(f"  Records in edinet.financial_data (before): {fd_count_before:,}")

    print()

    # 2. Migrate the data
    print("🔄 MIGRATING DATA:")
    print("-" * 60)

    migrate_sql = """
    INSERT INTO edinet.financial_data (
        edinet_code,
        company_name_jp,
        source_file,
        element_id,
        element_name_jp,
        context_ref,
        period_label_jp,
        period_type,
        period_label,
        unit_ref,
        unit_label,
        value,
        value_numeric,
        value_decimal,
        fiscal_year,
        period_start_date,
        fiscal_year_end,
        submission_date,
        data_category,
        data_subcategory
    )
    SELECT
        fr.edinet_code,
        COALESCE(fr.company_name, em.company_name_jp),
        'migrated_from_public.financial_reports',
        fr.element_id,
        fr.element_name_jp,
        fr.context_ref,
        fr.period_label_jp,
        fr.period_type,
        fr.period_label_jp,
        fr.unit_ref,
        fr.unit_type,
        fr.value,
        CASE
            WHEN fr.value ~ '^-?[0-9]+$' THEN fr.value::bigint
            ELSE NULL
        END,
        CASE
            WHEN fr.value ~ '^-?[0-9]+[.]?[0-9]*$' AND fr.value ~ '[.]' THEN fr.value::numeric
            ELSE NULL
        END,
        EXTRACT(YEAR FROM fr.fiscal_year_end)::integer,
        NULL,
        fr.fiscal_year_end,
        fr.submission_date,
        CASE
            WHEN fr.element_id LIKE '%Revenue%' OR fr.element_name_jp LIKE '%売上%' THEN 'Revenue'
            WHEN fr.element_id LIKE '%Profit%' OR fr.element_name_jp LIKE '%利益%' THEN 'Profit'
            WHEN fr.element_id LIKE '%Asset%' OR fr.element_name_jp LIKE '%資産%' THEN 'Assets'
            WHEN fr.element_id LIKE '%Liabilit%' OR fr.element_name_jp LIKE '%負債%' THEN 'Liabilities'
            WHEN fr.element_id LIKE '%Equity%' OR fr.element_name_jp LIKE '%資本%' THEN 'Equity'
            ELSE NULL
        END,
        NULL
    FROM public.financial_reports fr
    LEFT JOIN public.edinet_master em ON fr.edinet_code = em.edinet_code
    WHERE NOT EXISTS (
        SELECT 1 FROM edinet.financial_data fd
        WHERE fd.edinet_code = fr.edinet_code
        AND fd.element_id = fr.element_id
        AND fd.fiscal_year_end = fr.fiscal_year_end
        AND fd.context_ref = fr.context_ref
    );
    """

    cursor.execute(migrate_sql)
    migrated_count = cursor.rowcount
    conn.commit()

    print(f"  ✅ Migrated {migrated_count:,} records")

    # 3. Verify
    cursor.execute("SELECT COUNT(*) FROM edinet.financial_data")
    fd_count_after = cursor.fetchone()[0]

    print()
    print("✅ VERIFICATION:")
    print("-" * 60)
    print(f"  Records in edinet.financial_data (after): {fd_count_after:,}")
    print(f"  Records added: {fd_count_after - fd_count_before:,}")

    # 4. Drop the old table
    print()
    print("🗑️ CLEANUP:")
    print("-" * 60)

    cursor.execute("DROP TABLE IF EXISTS public.financial_reports CASCADE")
    conn.commit()
    print("  ✅ Dropped table public.financial_reports")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ COMPLETE")
    print("=" * 80)
    print()
    print("Summary:")
    print(f"  • Migrated {migrated_count:,} records to edinet.financial_data")
    print(f"  • Dropped public.financial_reports table")
    print(f"  • Total records in edinet.financial_data: {fd_count_after:,}")
    print()
    print("All financial data is now consolidated in the edinet schema!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    if conn:
        conn.rollback()