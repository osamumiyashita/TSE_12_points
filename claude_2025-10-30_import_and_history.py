#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import data from テーブル8 to excel.roic_wacc_ranking
AND create history table for tracking changes over time
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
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

# File path
EXCEL_FILE = r'G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\ROIC_Current_1+2_ranking_ver.2.xlsm'
SHEET_NAME = 'テーブル8'

def create_history_table(conn):
    """Create history table for tracking changes"""
    cursor = conn.cursor()

    print('='*80)
    print('CREATING HISTORY TABLE')
    print('='*80)

    # Create history table with same structure plus snapshot_date
    create_history_sql = """
    CREATE TABLE IF NOT EXISTS excel.roic_wacc_ranking_history (
        history_id SERIAL PRIMARY KEY,
        snapshot_date DATE NOT NULL,

        -- Original table columns (all 60 data columns)
        securities_code VARCHAR(10) NOT NULL,
        company_name VARCHAR(255),
        market_cap NUMERIC(20, 2),
        revenue NUMERIC(20, 2),
        operating_income NUMERIC(20, 2),
        operating_margin NUMERIC(10, 6),
        roe NUMERIC(10, 6),
        nopat_margin NUMERIC(10, 6),
        lean_invested_capital_ratio NUMERIC(10, 6),
        lean_roic NUMERIC(10, 6),
        wacc NUMERIC(10, 6),
        lean_roic_wacc_ratio NUMERIC(10, 6),
        ranking INTEGER,
        value_creation_ratio NUMERIC(10, 6),
        ranking_2 INTEGER,
        average_ranking NUMERIC(10, 2),
        pbr NUMERIC(10, 4),
        pbr_est_by_roic_wacc NUMERIC(10, 4),
        pbr_est_by_value_creation NUMERIC(10, 4),
        pbr_estimated NUMERIC(10, 4),
        upside NUMERIC(10, 4),
        net_income NUMERIC(20, 2),
        shareholders_equity NUMERIC(20, 2),
        r_squared NUMERIC(10, 6),
        unlevered_beta NUMERIC(10, 6),
        leverage_ratio NUMERIC(10, 6),
        risk_premium NUMERIC(10, 6),
        after_tax_interest_rate NUMERIC(10, 6),
        cost_of_equity NUMERIC(10, 6),
        after_tax_interest_rate_3 NUMERIC(10, 6),
        interest_bearing_debt NUMERIC(20, 2),
        interest_bearing_debt_4 NUMERIC(20, 2),
        simple_roic NUMERIC(10, 6),
        average_upside NUMERIC(10, 4),
        per NUMERIC(10, 4),
        value_creation_evaluation TEXT,
        enterprise_value_creation NUMERIC(20, 2),
        previous_fiscal_year INTEGER,
        plan_fiscal_year INTEGER,
        company_name_2 VARCHAR(255),
        company_name_3 VARCHAR(255),
        coe NUMERIC(10, 6),
        unlevered_beta_2 NUMERIC(10, 6),
        debt_equity_ratio NUMERIC(10, 6),
        rsq NUMERIC(10, 6),
        net_income_2 NUMERIC(20, 2),
        listing_date DATE,
        net_income_plus NUMERIC(20, 2),
        mv NUMERIC(20, 2),
        per_2 NUMERIC(10, 4),
        tse_industry VARCHAR(100),
        tse_section VARCHAR(50),
        en_name VARCHAR(255),
        total_invested_capital NUMERIC(20, 2),
        invested_capital_revenue_ratio NUMERIC(10, 6),
        business_invested_capital NUMERIC(20, 2),
        business_inv_capital_ratio NUMERIC(10, 6),
        improvement_period_flag VARCHAR(50),
        index_value NUMERIC(10, 2),
        improvement_period_flag_2 VARCHAR(50),

        -- Metadata
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        -- Constraints
        CONSTRAINT unique_snapshot_securities UNIQUE (snapshot_date, securities_code)
    )
    """

    cursor.execute(create_history_sql)

    # Create indexes on history table
    history_indexes = [
        ("idx_history_snapshot_date", "snapshot_date"),
        ("idx_history_securities_code", "securities_code"),
        ("idx_history_ranking", "ranking"),
    ]

    for idx_name, column in history_indexes:
        cursor.execute(f"""
            CREATE INDEX IF NOT EXISTS {idx_name}
            ON excel.roic_wacc_ranking_history({column})
        """)

    conn.commit()
    print('✓ Created history table: excel.roic_wacc_ranking_history')
    print('✓ Created indexes on history table')

def import_excel_data(conn):
    """Import data from Excel to PostgreSQL"""
    cursor = conn.cursor()

    print('\n' + '='*80)
    print('IMPORTING DATA FROM EXCEL')
    print('='*80)

    # Read Excel file (skip first row which is header)
    print(f'\n📖 Reading Excel file: {SHEET_NAME}')
    df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME, header=0)

    # Skip the first row (header row) and get actual data
    df = df.iloc[1:]  # Skip row 0 which contains column names

    print(f'✓ Loaded {len(df):,} rows')

    # Prepare data for insert
    print('\n📝 Preparing data for import...')
    data = []

    for idx, row in df.iterrows():
        try:
            # Map Excel columns to database columns
            record = (
                str(row.iloc[0]) if pd.notna(row.iloc[0]) else None,  # securities_code
                str(row.iloc[1]) if pd.notna(row.iloc[1]) else None,  # company_name
                float(row.iloc[2]) if pd.notna(row.iloc[2]) else None,  # market_cap
                float(row.iloc[3]) if pd.notna(row.iloc[3]) else None,  # revenue
                float(row.iloc[4]) if pd.notna(row.iloc[4]) else None,  # operating_income
                float(row.iloc[5]) if pd.notna(row.iloc[5]) else None,  # operating_margin
                float(row.iloc[6]) if pd.notna(row.iloc[6]) else None,  # roe
                float(row.iloc[7]) if pd.notna(row.iloc[7]) else None,  # nopat_margin
                float(row.iloc[8]) if pd.notna(row.iloc[8]) else None,  # lean_invested_capital_ratio
                float(row.iloc[9]) if pd.notna(row.iloc[9]) else None,  # lean_roic
                float(row.iloc[10]) if pd.notna(row.iloc[10]) else None,  # wacc
                float(row.iloc[11]) if pd.notna(row.iloc[11]) else None,  # lean_roic_wacc_ratio
                int(row.iloc[12]) if pd.notna(row.iloc[12]) else None,  # ranking
                float(row.iloc[13]) if pd.notna(row.iloc[13]) else None,  # value_creation_ratio
                int(row.iloc[14]) if pd.notna(row.iloc[14]) else None,  # ranking_2
                float(row.iloc[15]) if pd.notna(row.iloc[15]) else None,  # average_ranking
                float(row.iloc[16]) if pd.notna(row.iloc[16]) else None,  # pbr
                float(row.iloc[17]) if pd.notna(row.iloc[17]) else None,  # pbr_est_by_roic_wacc
                float(row.iloc[18]) if pd.notna(row.iloc[18]) else None,  # pbr_est_by_value_creation
                float(row.iloc[19]) if pd.notna(row.iloc[19]) else None,  # pbr_estimated
                float(row.iloc[20]) if pd.notna(row.iloc[20]) else None,  # upside
                float(row.iloc[21]) if pd.notna(row.iloc[21]) else None,  # net_income
                float(row.iloc[22]) if pd.notna(row.iloc[22]) else None,  # shareholders_equity
                float(row.iloc[23]) if pd.notna(row.iloc[23]) else None,  # r_squared
                float(row.iloc[24]) if pd.notna(row.iloc[24]) else None,  # unlevered_beta
                float(row.iloc[25]) if pd.notna(row.iloc[25]) else None,  # leverage_ratio
                float(row.iloc[26]) if pd.notna(row.iloc[26]) else None,  # risk_premium
                float(row.iloc[27]) if pd.notna(row.iloc[27]) else None,  # after_tax_interest_rate
                float(row.iloc[28]) if pd.notna(row.iloc[28]) else None,  # cost_of_equity
                float(row.iloc[29]) if pd.notna(row.iloc[29]) else None,  # after_tax_interest_rate_3
                float(row.iloc[30]) if pd.notna(row.iloc[30]) else None,  # interest_bearing_debt
                float(row.iloc[31]) if pd.notna(row.iloc[31]) else None,  # interest_bearing_debt_4
                float(row.iloc[32]) if pd.notna(row.iloc[32]) else None,  # simple_roic
                float(row.iloc[33]) if pd.notna(row.iloc[33]) else None,  # average_upside
                float(row.iloc[34]) if pd.notna(row.iloc[34]) else None,  # per
                str(row.iloc[35]) if pd.notna(row.iloc[35]) else None,  # value_creation_evaluation
                float(row.iloc[36]) if pd.notna(row.iloc[36]) else None,  # enterprise_value_creation
                int(row.iloc[37]) if pd.notna(row.iloc[37]) else None,  # previous_fiscal_year
                int(row.iloc[38]) if pd.notna(row.iloc[38]) else None,  # plan_fiscal_year
                str(row.iloc[39]) if pd.notna(row.iloc[39]) else None,  # company_name_2
                str(row.iloc[40]) if pd.notna(row.iloc[40]) else None,  # company_name_3
                float(row.iloc[41]) if pd.notna(row.iloc[41]) else None,  # coe
                float(row.iloc[42]) if pd.notna(row.iloc[42]) else None,  # unlevered_beta_2
                float(row.iloc[43]) if pd.notna(row.iloc[43]) else None,  # debt_equity_ratio
                float(row.iloc[44]) if pd.notna(row.iloc[44]) else None,  # rsq
                float(row.iloc[45]) if pd.notna(row.iloc[45]) else None,  # net_income_2
                pd.to_datetime(row.iloc[46]) if pd.notna(row.iloc[46]) else None,  # listing_date
                float(row.iloc[47]) if pd.notna(row.iloc[47]) else None,  # net_income_plus
                float(row.iloc[48]) if pd.notna(row.iloc[48]) else None,  # mv
                float(row.iloc[49]) if pd.notna(row.iloc[49]) else None,  # per_2
                str(row.iloc[50]) if pd.notna(row.iloc[50]) else None,  # tse_industry
                str(row.iloc[51]) if pd.notna(row.iloc[51]) else None,  # tse_section
                str(row.iloc[52]) if pd.notna(row.iloc[52]) else None,  # en_name
                float(row.iloc[53]) if pd.notna(row.iloc[53]) else None,  # total_invested_capital
                float(row.iloc[54]) if pd.notna(row.iloc[54]) else None,  # invested_capital_revenue_ratio
                float(row.iloc[55]) if pd.notna(row.iloc[55]) else None,  # business_invested_capital
                float(row.iloc[56]) if pd.notna(row.iloc[56]) else None,  # business_inv_capital_ratio
                str(row.iloc[57]) if pd.notna(row.iloc[57]) else None,  # improvement_period_flag
                float(row.iloc[58]) if pd.notna(row.iloc[58]) else None,  # index_value
                str(row.iloc[59]) if pd.notna(row.iloc[59]) else None,  # improvement_period_flag_2
            )
            data.append(record)
        except Exception as e:
            print(f'⚠️  Error processing row {idx}: {e}')
            continue

    print(f'✓ Prepared {len(data):,} records for import')

    # Truncate existing data
    print('\n🗑️  Truncating existing data...')
    cursor.execute('TRUNCATE TABLE excel.roic_wacc_ranking RESTART IDENTITY CASCADE')
    print('✓ Existing data cleared')

    # Insert data
    print('\n💾 Inserting data into excel.roic_wacc_ranking...')

    insert_sql = """
        INSERT INTO excel.roic_wacc_ranking (
            securities_code, company_name, market_cap, revenue, operating_income,
            operating_margin, roe, nopat_margin, lean_invested_capital_ratio,
            lean_roic, wacc, lean_roic_wacc_ratio, ranking, value_creation_ratio,
            ranking_2, average_ranking, pbr, pbr_est_by_roic_wacc,
            pbr_est_by_value_creation, pbr_estimated, upside, net_income,
            shareholders_equity, r_squared, unlevered_beta, leverage_ratio,
            risk_premium, after_tax_interest_rate, cost_of_equity,
            after_tax_interest_rate_3, interest_bearing_debt, interest_bearing_debt_4,
            simple_roic, average_upside, per, value_creation_evaluation,
            enterprise_value_creation, previous_fiscal_year, plan_fiscal_year,
            company_name_2, company_name_3, coe, unlevered_beta_2, debt_equity_ratio,
            rsq, net_income_2, listing_date, net_income_plus, mv, per_2,
            tse_industry, tse_section, en_name, total_invested_capital,
            invested_capital_revenue_ratio, business_invested_capital,
            business_inv_capital_ratio, improvement_period_flag, index_value,
            improvement_period_flag_2
        ) VALUES %s
    """

    execute_values(cursor, insert_sql, data, page_size=1000)
    conn.commit()

    print(f'✅ Imported {len(data):,} records into excel.roic_wacc_ranking')

    return len(data)

def create_history_snapshot(conn, snapshot_date=None):
    """Create a snapshot in history table"""
    cursor = conn.cursor()

    if snapshot_date is None:
        snapshot_date = datetime.now().date()

    print('\n' + '='*80)
    print(f'CREATING HISTORY SNAPSHOT: {snapshot_date}')
    print('='*80)

    # Copy current data to history table
    insert_history_sql = f"""
        INSERT INTO excel.roic_wacc_ranking_history (
            snapshot_date, securities_code, company_name, market_cap, revenue,
            operating_income, operating_margin, roe, nopat_margin,
            lean_invested_capital_ratio, lean_roic, wacc, lean_roic_wacc_ratio,
            ranking, value_creation_ratio, ranking_2, average_ranking, pbr,
            pbr_est_by_roic_wacc, pbr_est_by_value_creation, pbr_estimated,
            upside, net_income, shareholders_equity, r_squared, unlevered_beta,
            leverage_ratio, risk_premium, after_tax_interest_rate, cost_of_equity,
            after_tax_interest_rate_3, interest_bearing_debt, interest_bearing_debt_4,
            simple_roic, average_upside, per, value_creation_evaluation,
            enterprise_value_creation, previous_fiscal_year, plan_fiscal_year,
            company_name_2, company_name_3, coe, unlevered_beta_2, debt_equity_ratio,
            rsq, net_income_2, listing_date, net_income_plus, mv, per_2,
            tse_industry, tse_section, en_name, total_invested_capital,
            invested_capital_revenue_ratio, business_invested_capital,
            business_inv_capital_ratio, improvement_period_flag, index_value,
            improvement_period_flag_2
        )
        SELECT
            '{snapshot_date}'::DATE, securities_code, company_name, market_cap, revenue,
            operating_income, operating_margin, roe, nopat_margin,
            lean_invested_capital_ratio, lean_roic, wacc, lean_roic_wacc_ratio,
            ranking, value_creation_ratio, ranking_2, average_ranking, pbr,
            pbr_est_by_roic_wacc, pbr_est_by_value_creation, pbr_estimated,
            upside, net_income, shareholders_equity, r_squared, unlevered_beta,
            leverage_ratio, risk_premium, after_tax_interest_rate, cost_of_equity,
            after_tax_interest_rate_3, interest_bearing_debt, interest_bearing_debt_4,
            simple_roic, average_upside, per, value_creation_evaluation,
            enterprise_value_creation, previous_fiscal_year, plan_fiscal_year,
            company_name_2, company_name_3, coe, unlevered_beta_2, debt_equity_ratio,
            rsq, net_income_2, listing_date, net_income_plus, mv, per_2,
            tse_industry, tse_section, en_name, total_invested_capital,
            invested_capital_revenue_ratio, business_invested_capital,
            business_inv_capital_ratio, improvement_period_flag, index_value,
            improvement_period_flag_2
        FROM excel.roic_wacc_ranking
        ON CONFLICT (snapshot_date, securities_code) DO NOTHING
    """

    cursor.execute(insert_history_sql)
    snapshot_count = cursor.rowcount
    conn.commit()

    print(f'✅ Created snapshot with {snapshot_count:,} records for {snapshot_date}')

    return snapshot_count

def main():
    """Main execution"""
    print('='*80)
    print('ROIC/WACC RANKING DATA IMPORT & HISTORY SETUP')
    print('='*80)

    # Connect to database
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        # Step 1: Create history table
        create_history_table(conn)

        # Step 2: Import data from Excel
        record_count = import_excel_data(conn)

        # Step 3: Create initial history snapshot
        snapshot_count = create_history_snapshot(conn)

        # Final summary
        print('\n' + '='*80)
        print('IMPORT COMPLETE')
        print('='*80)
        print(f'✅ Imported {record_count:,} records to excel.roic_wacc_ranking')
        print(f'✅ Created history snapshot with {snapshot_count:,} records')
        print('\n📊 Database Status:')

        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking')
        current_count = cursor.fetchone()[0]
        print(f'  - Current table: {current_count:,} records')

        cursor.execute('SELECT COUNT(DISTINCT snapshot_date) FROM excel.roic_wacc_ranking_history')
        snapshot_dates = cursor.fetchone()[0]
        print(f'  - History snapshots: {snapshot_dates} date(s)')

        cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking_history')
        history_count = cursor.fetchone()[0]
        print(f'  - Total history records: {history_count:,}')

        print('\n✅ Setup complete! You can now:')
        print('  1. Query current data: SELECT * FROM excel.roic_wacc_ranking')
        print('  2. View history: SELECT * FROM excel.roic_wacc_ranking_history')
        print('  3. Compare periods: JOIN history table on snapshot_date')

    except Exception as e:
        print(f'\n❌ Error: {e}')
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
