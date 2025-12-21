#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create complete_financial_reports view with company_code (securities_code)
This view is needed because external databases use company_code (4-digit) as FK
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

def create_complete_financial_reports_view():
    """Create the complete_financial_reports view"""

    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print('='*80)
    print('CREATING VIEW: complete_financial_reports')
    print('='*80)

    # Drop view if exists
    cursor.execute('DROP VIEW IF EXISTS public.complete_financial_reports CASCADE')
    print('\n✓ Dropped existing view (if any)')

    # Create view with company_code (securities_code) joined from edinet_master
    create_view_sql = """
    CREATE VIEW public.complete_financial_reports AS
    SELECT
        fr.id,
        fr.edinet_code,
        em.securities_code AS company_code,
        em.company_name_jp,
        em.company_name_en,
        fr.fiscal_year_end,
        fr.submission_date,
        fr.element_id,
        fr.element_name_jp,
        fr.period_type,
        fr.period_label_jp,
        fr.context_ref,
        fr.unit_ref,
        fr.unit_type,
        fr.decimals,
        fr.value,
        fr.created_at,
        fr.updated_at
    FROM
        public.financial_reports fr
    LEFT JOIN
        public.edinet_master em ON fr.edinet_code = em.edinet_code
    """

    cursor.execute(create_view_sql)
    conn.commit()
    print('✓ Created view: complete_financial_reports')

    # Verify the view
    cursor.execute('SELECT COUNT(*) FROM public.complete_financial_reports')
    count = cursor.fetchone()[0]
    print(f'\n✓ View contains: {count:,} records')

    # Show sample data
    print('\n' + '='*80)
    print('SAMPLE DATA (First 5 records):')
    print('='*80)
    cursor.execute("""
        SELECT edinet_code, company_code, company_name_jp, element_name_jp, value
        FROM public.complete_financial_reports
        WHERE company_code IS NOT NULL
        LIMIT 5
    """)
    samples = cursor.fetchall()
    for i, sample in enumerate(samples, 1):
        print(f'\n{i}. EDINET: {sample[0]} | Company Code: {sample[1]}')
        print(f'   Company: {sample[2]}')
        print(f'   Element: {sample[3]}')
        print(f'   Value: {sample[4]}')

    # Count records with company_code
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            COUNT(company_code) as with_company_code,
            COUNT(*) - COUNT(company_code) as without_company_code
        FROM public.complete_financial_reports
    """)
    stats = cursor.fetchone()
    print('\n' + '='*80)
    print('COMPANY_CODE STATISTICS:')
    print('='*80)
    print(f'Total records: {stats[0]:,}')
    print(f'With company_code: {stats[1]:,} ({stats[1]*100/stats[0]:.1f}%)')
    print(f'Without company_code: {stats[2]:,} ({stats[2]*100/stats[0]:.1f}%)')

    # Show view columns
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'complete_financial_reports'
        ORDER BY ordinal_position
    """)
    columns = cursor.fetchall()
    print('\n' + '='*80)
    print('VIEW COLUMNS:')
    print('='*80)
    for col in columns:
        print(f'  - {col[0]}: {col[1]}')

    print('\n' + '='*80)
    print('VIEW CREATED SUCCESSFULLY')
    print('='*80)
    print('\nThis view can be used for:')
    print('  1. Joining with external databases using company_code (4-digit)')
    print('  2. Research and analysis with company names included')
    print('  3. Export to CSV/Excel with all relevant fields')

    conn.close()

if __name__ == "__main__":
    create_complete_financial_reports_view()
