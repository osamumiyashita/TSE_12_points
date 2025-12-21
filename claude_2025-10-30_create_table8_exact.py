#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create excel.roic_wacc_ranking table matching テーブル8 structure EXACTLY
Based on: ROIC_Current_1+2_ranking_ver.2.xlsm / Sheet: テーブル8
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
    """Create the roic_wacc_ranking table matching テーブル8 structure"""

    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print('='*80)
    print('CREATING TABLE: excel.roic_wacc_ranking')
    print('Based on: テーブル8 (60 columns)')
    print('='*80)

    # Drop table if exists
    cursor.execute('DROP TABLE IF EXISTS excel.roic_wacc_ranking CASCADE')
    print('\n✓ Dropped existing table (if any)')

    # Create table matching テーブル8 structure
    # Column names are mapped from Japanese to English for PostgreSQL compatibility
    create_table_sql = """
    CREATE TABLE excel.roic_wacc_ranking (
        id SERIAL PRIMARY KEY,

        -- 1-2: Company Identification
        securities_code VARCHAR(10) NOT NULL,           -- 証券コード
        company_name VARCHAR(255),                      -- 会社名

        -- 3-7: Basic Financial Metrics
        market_cap NUMERIC(20, 2),                     -- 時価総額
        revenue NUMERIC(20, 2),                         -- 売上高
        operating_income NUMERIC(20, 2),                -- 営業利益
        operating_margin NUMERIC(10, 6),                -- 営業利益率
        roe NUMERIC(10, 6),                             -- ROE

        -- 8-12: ROIC/WACC Metrics
        nopat_margin NUMERIC(10, 6),                    -- NOPATマージン
        lean_invested_capital_ratio NUMERIC(10, 6),     -- リーン投下資本売上高比率
        lean_roic NUMERIC(10, 6),                       -- リーンROIC
        wacc NUMERIC(10, 6),                            -- WACC
        lean_roic_wacc_ratio NUMERIC(10, 6),            -- リーンROIC/WACC

        -- 13-16: Rankings
        ranking INTEGER,                                 -- ランキング
        value_creation_ratio NUMERIC(10, 6),            -- 売上高価値創造率
        ranking_2 INTEGER,                               -- ランキング2
        average_ranking NUMERIC(10, 2),                 -- 平均ランキング

        -- 17-21: PBR and Valuation
        pbr NUMERIC(10, 4),                             -- PBR
        pbr_est_by_roic_wacc NUMERIC(10, 4),           -- リーンROIC/WACCによるPRB推計
        pbr_est_by_value_creation NUMERIC(10, 4),      -- 売上高価値創造率によるPRB推計
        pbr_estimated NUMERIC(10, 4),                   -- 推計PBR
        upside NUMERIC(10, 4),                          -- アップサイド

        -- 22-23: Profit and Equity
        net_income NUMERIC(20, 2),                      -- 当期利益
        shareholders_equity NUMERIC(20, 2),             -- 株主資本

        -- 24-30: Risk Metrics
        r_squared NUMERIC(10, 6),                       -- 決定係数
        unlevered_beta NUMERIC(10, 6),                  -- 推計無負債β
        leverage_ratio NUMERIC(10, 6),                  -- レバレッジ係数
        risk_premium NUMERIC(10, 6),                    -- 推計リスクプレミアム
        after_tax_interest_rate NUMERIC(10, 6),        -- 推計税引後支払い利子率
        cost_of_equity NUMERIC(10, 6),                 -- 株主資本コスト
        after_tax_interest_rate_3 NUMERIC(10, 6),      -- 推計税引後支払い利子率3

        -- 31-35: Debt and Additional Metrics
        interest_bearing_debt NUMERIC(20, 2),          -- 有利子負債
        interest_bearing_debt_4 NUMERIC(20, 2),        -- 有利子負債4
        simple_roic NUMERIC(10, 6),                    -- シンプルROIC
        average_upside NUMERIC(10, 4),                 -- average_upside
        per NUMERIC(10, 4),                            -- per

        -- 36-39: Evaluation and Period
        value_creation_evaluation TEXT,                 -- 価値創造力と評価
        enterprise_value_creation NUMERIC(20, 2),      -- 企業価値創造額
        previous_fiscal_year INTEGER,                   -- 直前年度決算
        plan_fiscal_year INTEGER,                       -- 会社計画年度決算

        -- 40-41: Alternative Company Names
        company_name_2 VARCHAR(255),                    -- 会社名２
        company_name_3 VARCHAR(255),                    -- 会社名３

        -- 42-46: Additional Risk Metrics
        coe NUMERIC(10, 6),                            -- COE
        unlevered_beta_2 NUMERIC(10, 6),               -- 無負債β
        debt_equity_ratio NUMERIC(10, 6),              -- D/Eレシオ
        rsq NUMERIC(10, 6),                            -- RSQ
        net_income_2 NUMERIC(20, 2),                   -- 当期利益２

        -- 47-53: Market Information
        listing_date DATE,                              -- 上場日
        net_income_plus NUMERIC(20, 2),                -- 当期利益＋
        mv NUMERIC(20, 2),                             -- mv
        per_2 NUMERIC(10, 4),                          -- PER2
        tse_industry VARCHAR(100),                      -- 東証業種
        tse_section VARCHAR(50),                        -- 東証区分
        en_name VARCHAR(255),                           -- en_name

        -- 54-57: Invested Capital Metrics
        total_invested_capital NUMERIC(20, 2),         -- 調達投下資本
        invested_capital_revenue_ratio NUMERIC(10, 6), -- 調達投下資本売上高比
        business_invested_capital NUMERIC(20, 2),      -- 事業投下資本
        business_inv_capital_ratio NUMERIC(10, 6),     -- 事業投下資本売上高比率

        -- 58-60: Index and Flags
        improvement_period_flag VARCHAR(50),           -- 改善期間該当銘柄
        index_value NUMERIC(10, 2),                    -- インデックス
        improvement_period_flag_2 VARCHAR(50),         -- 改善期間該当銘柄2

        -- Metadata
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        -- Constraints
        CONSTRAINT unique_securities_code UNIQUE (securities_code)
    )
    """

    cursor.execute(create_table_sql)
    conn.commit()
    print('✓ Created table: excel.roic_wacc_ranking (63 columns total)')

    # Create indexes
    print('\n' + '='*80)
    print('CREATING INDEXES:')
    print('='*80)

    indexes = [
        ("idx_rw_securities_code", "securities_code"),
        ("idx_rw_ranking", "ranking"),
        ("idx_rw_ranking_2", "ranking_2"),
        ("idx_rw_average_ranking", "average_ranking"),
        ("idx_rw_upside", "upside"),
        ("idx_rw_lean_roic_wacc", "lean_roic_wacc_ratio"),
    ]

    for idx_name, column in indexes:
        cursor.execute(f'CREATE INDEX {idx_name} ON excel.roic_wacc_ranking({column})')
        print(f'  ✓ Created index: {idx_name} on {column}')

    conn.commit()

    # Show column count and sample
    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'excel' AND table_name = 'roic_wacc_ranking'
        ORDER BY ordinal_position
    """)
    columns = cursor.fetchall()

    print('\n' + '='*80)
    print('TABLE CREATED SUCCESSFULLY')
    print('='*80)
    print(f'Total columns: {len(columns)}')
    print(f'  - 60 data columns (matching テーブル8)')
    print(f'  - 3 metadata columns (id, created_at, updated_at)')
    print(f'\nFirst 20 columns:')
    for i, col in enumerate(columns[:20], 1):
        print(f'  {i:2d}. {col[0]}')
    print(f'  ... and {len(columns) - 20} more columns')

    print('\n✅ Table is ready to import data from テーブル8!')

    conn.close()

if __name__ == "__main__":
    create_roic_wacc_ranking_table()
