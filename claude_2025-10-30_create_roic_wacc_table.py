#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create roic_wacc_ranking table in excel schema
This table will store ROIC and WACC analysis for company ranking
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

def create_roic_wacc_ranking_table():
    """Create the roic_wacc_ranking table in excel schema"""

    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print('='*80)
    print('CREATING TABLE: excel.roic_wacc_ranking')
    print('='*80)

    # Drop table if exists
    cursor.execute('DROP TABLE IF EXISTS excel.roic_wacc_ranking CASCADE')
    print('\n✓ Dropped existing table (if any)')

    # Create table
    create_table_sql = """
    CREATE TABLE excel.roic_wacc_ranking (
        id SERIAL PRIMARY KEY,
        company_code VARCHAR(10) NOT NULL,
        edinet_code VARCHAR(10),
        company_name_jp VARCHAR(255),
        company_name_en VARCHAR(255),
        fiscal_year_end DATE,

        -- ROIC Components
        nopat NUMERIC(20, 2),                    -- Net Operating Profit After Tax
        invested_capital NUMERIC(20, 2),         -- Total Invested Capital
        roic_percent NUMERIC(10, 4),             -- ROIC (%)

        -- WACC Components
        cost_of_equity NUMERIC(10, 4),           -- Cost of Equity (%)
        cost_of_debt NUMERIC(10, 4),             -- Cost of Debt (%)
        equity_weight NUMERIC(10, 4),            -- Equity Weight (%)
        debt_weight NUMERIC(10, 4),              -- Debt Weight (%)
        wacc_percent NUMERIC(10, 4),             -- WACC (%)

        -- Value Creation Metrics
        roic_minus_wacc NUMERIC(10, 4),          -- ROIC - WACC (Spread)
        value_creation_score NUMERIC(10, 4),     -- Value Creation Score

        -- Ranking
        roic_rank INTEGER,                        -- Rank by ROIC
        wacc_rank INTEGER,                        -- Rank by WACC (lower is better)
        spread_rank INTEGER,                      -- Rank by ROIC-WACC spread
        overall_rank INTEGER,                     -- Overall ranking

        -- Additional Financial Metrics
        total_assets NUMERIC(20, 2),
        total_equity NUMERIC(20, 2),
        total_debt NUMERIC(20, 2),
        revenue NUMERIC(20, 2),
        operating_income NUMERIC(20, 2),
        net_income NUMERIC(20, 2),

        -- Industry Classification
        industry_code VARCHAR(10),
        industry_name VARCHAR(255),
        sector_name VARCHAR(255),

        -- Metadata
        calculation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        data_source VARCHAR(100),
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        -- Constraints
        CONSTRAINT unique_company_fiscal UNIQUE (company_code, fiscal_year_end)
    )
    """

    cursor.execute(create_table_sql)
    conn.commit()
    print('✓ Created table: excel.roic_wacc_ranking')

    # Create indexes
    print('\n' + '='*80)
    print('CREATING INDEXES:')
    print('='*80)

    indexes = [
        ("idx_roic_wacc_company_code", "company_code"),
        ("idx_roic_wacc_edinet_code", "edinet_code"),
        ("idx_roic_wacc_fiscal_year", "fiscal_year_end"),
        ("idx_roic_wacc_roic_rank", "roic_rank"),
        ("idx_roic_wacc_overall_rank", "overall_rank"),
        ("idx_roic_wacc_spread", "roic_minus_wacc"),
    ]

    for idx_name, column in indexes:
        cursor.execute(f'CREATE INDEX {idx_name} ON excel.roic_wacc_ranking({column})')
        print(f'  ✓ Created index: {idx_name} on {column}')

    conn.commit()

    # Show table structure
    print('\n' + '='*80)
    print('TABLE STRUCTURE:')
    print('='*80)
    cursor.execute("""
        SELECT column_name, data_type, character_maximum_length, is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'excel' AND table_name = 'roic_wacc_ranking'
        ORDER BY ordinal_position
    """)
    columns = cursor.fetchall()
    print(f'\nTotal columns: {len(columns)}')
    print('\nKey columns:')
    for col in columns[:15]:  # Show first 15 columns
        nullable = 'NULL' if col[3] == 'YES' else 'NOT NULL'
        max_len = f'({col[2]})' if col[2] else ''
        print(f'  - {col[0]}: {col[1]}{max_len} {nullable}')

    if len(columns) > 15:
        print(f'  ... and {len(columns) - 15} more columns')

    # Show table info
    cursor.execute("""
        SELECT
            pg_size_pretty(pg_total_relation_size('excel.roic_wacc_ranking')) as total_size,
            pg_size_pretty(pg_relation_size('excel.roic_wacc_ranking')) as table_size,
            pg_size_pretty(pg_total_relation_size('excel.roic_wacc_ranking') -
                          pg_relation_size('excel.roic_wacc_ranking')) as index_size
    """)
    sizes = cursor.fetchone()

    print('\n' + '='*80)
    print('TABLE INFORMATION:')
    print('='*80)
    print(f'Schema: excel')
    print(f'Table: roic_wacc_ranking')
    print(f'Total Size: {sizes[0]}')
    print(f'Table Size: {sizes[1]}')
    print(f'Index Size: {sizes[2]}')

    # Get row count
    cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking')
    count = cursor.fetchone()[0]
    print(f'Current Rows: {count:,}')

    print('\n' + '='*80)
    print('TABLE CREATED SUCCESSFULLY')
    print('='*80)
    print('\nThis table is designed to store:')
    print('  1. ROIC (Return on Invested Capital) calculations')
    print('  2. WACC (Weighted Average Cost of Capital) calculations')
    print('  3. Value creation metrics (ROIC - WACC spread)')
    print('  4. Company rankings by various metrics')
    print('  5. Financial metrics for analysis')
    print('\nNext steps:')
    print('  - Populate data from complete_financial_reports view')
    print('  - Calculate ROIC and WACC for each company')
    print('  - Generate rankings')
    print('  - Export to Excel for analysis')

    conn.close()

if __name__ == "__main__":
    create_roic_wacc_ranking_table()
