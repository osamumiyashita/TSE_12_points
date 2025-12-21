#!/usr/bin/env python3
"""
Import Quarterly ROIC Data from GCC9BOX.xlsm to PostgreSQL
=====================================================
Purpose: Import ROIC_P__2__QTR_org sheet data with historical tracking
Source: GCC9BOX.xlsm
Target: excel.quarterly_roic_data and excel.quarterly_roic_history
Created: 2025-12-08
"""

import openpyxl
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
import sys
import argparse
import json

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Excel file path
EXCEL_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\3000_tool\9000_GCC9BOX\GCC9BOX.xlsm"

# Column mapping (Japanese headers to English database columns)
COLUMN_MAPPING = {
    'code': 'securities_code',
    '日本語名称': 'company_name_jp',
    '5期前現預金': 'cash_deposits_5q',
    '4期前現預金': 'cash_deposits_4q',
    '3期前現預金': 'cash_deposits_3q',
    '2期前現預金': 'cash_deposits_2q',
    '1期前現預金': 'cash_deposits_1q',
    '0期前現預金': 'cash_deposits_0q',
    '5期前短期有価証券': 'short_term_securities_5q',
    '4期前短期有価証券': 'short_term_securities_4q',
    '3期前短期有価証券': 'short_term_securities_3q',
    '2期前短期有価証券': 'short_term_securities_2q',
    '1期前短期有価証券': 'short_term_securities_1q',
    '0期前短期有価証券': 'short_term_securities_0q',
    '5期前売上債権': 'trade_receivables_5q',
    '4期前売上債権': 'trade_receivables_4q',
    '3期前売上債権': 'trade_receivables_3q',
    '2期前売上債権': 'trade_receivables_2q',
    '1期前売上債権': 'trade_receivables_1q',
    '0期前売上債権': 'trade_receivables_0q',
    '5期前棚卸資産': 'inventory_5q',
    '4期前棚卸資産': 'inventory_4q',
    '3期前棚卸資産': 'inventory_3q',
    '2期前棚卸資産': 'inventory_2q',
    '1期前棚卸資産': 'inventory_1q',
    '0期前棚卸資産': 'inventory_0q',
    '5期前流動資産': 'current_assets_5q',
    '4期前流動資産': 'current_assets_4q',
    '3期前流動資産': 'current_assets_3q',
    '2期前流動資産': 'current_assets_2q',
    '1期前流動資産': 'current_assets_1q',
    '0期前流動資産': 'current_assets_0q',
    '5期前有形固定資産': 'tangible_assets_5q',
    '4期前有形固定資産': 'tangible_assets_4q',
    '3期前有形固定資産': 'tangible_assets_3q',
    '2期前有形固定資産': 'tangible_assets_2q',
    '1期前有形固定資産': 'tangible_assets_1q',
    '0期前有形固定資産': 'tangible_assets_0q',
    '5期前償却対象資産': 'depreciable_assets_5q',
    '4期前償却対象資産': 'depreciable_assets_4q',
    '3期前償却対象資産': 'depreciable_assets_3q',
    '2期前償却対象資産': 'depreciable_assets_2q',
    '1期前償却対象資産': 'depreciable_assets_1q',
    '0期前償却対象資産': 'depreciable_assets_0q',
    '5期前土地': 'land_5q',
    '4期前土地': 'land_4q',
    '3期前土地': 'land_3q',
    '2期前土地': 'land_2q',
    '1期前土地': 'land_1q',
    '0期前土地': 'land_0q',
    '5期前投資有価証券': 'investment_securities_5q',
    '4期前投資有価証券': 'investment_securities_4q',
    '3期前投資有価証券': 'investment_securities_3q',
    '2期前投資有価証券': 'investment_securities_2q',
    '1期前投資有価証券': 'investment_securities_1q',
    '0期前投資有価証券': 'investment_securities_0q',
    '5期前総資産': 'total_assets_5q',
    '4期前総資産': 'total_assets_4q',
    '3期前総資産': 'total_assets_3q',
    '2期前総資産': 'total_assets_2q',
    '1期前総資産': 'total_assets_1q',
    '0期前総資産': 'total_assets_0q',
    '5期前支払債務': 'trade_payables_5q',
    '4期前支払債務': 'trade_payables_4q',
    '3期前支払債務': 'trade_payables_3q',
    '2期前支払債務': 'trade_payables_2q',
    '1期前支払債務': 'trade_payables_1q',
    '0期前支払債務': 'trade_payables_0q',
    '5期前流動負債': 'current_liabilities_5q',
    '4期前流動負債': 'current_liabilities_4q',
    '3期前流動負債': 'current_liabilities_3q',
    '2期前流動負債': 'current_liabilities_2q',
    '1期前流動負債': 'current_liabilities_1q',
    '0期前流動負債': 'current_liabilities_0q',
    '5期前短期有利子負債': 'short_term_debt_5q',
    '4期前短期有利子負債': 'short_term_debt_4q',
    '3期前短期有利子負債': 'short_term_debt_3q',
    '2期前短期有利子負債': 'short_term_debt_2q',
    '1期前短期有利子負債': 'short_term_debt_1q',
    '0期前短期有利子負債': 'short_term_debt_0q',
    '5期前固定負債': 'fixed_liabilities_5q',
    '4期前固定負債': 'fixed_liabilities_4q',
    '3期前固定負債': 'fixed_liabilities_3q',
    '2期前固定負債': 'fixed_liabilities_2q',
    '1期前固定負債': 'fixed_liabilities_1q',
    '0期前固定負債': 'fixed_liabilities_0q',
    '5期前長期有利子負債': 'long_term_debt_5q',
    '4期前長期有利子負債': 'long_term_debt_4q',
    '3期前長期有利子負債': 'long_term_debt_3q',
    '2期前長期有利子負債': 'long_term_debt_2q',
    '1期前長期有利子負債': 'long_term_debt_1q',
    '0期前長期有利子負債': 'long_term_debt_0q',
    '5期前有利子負債': 'total_debt_5q',
    '4期前有利子負債': 'total_debt_4q',
    '3期前有利子負債': 'total_debt_3q',
    '2期前有利子負債': 'total_debt_2q',
    '1期前有利子負債': 'total_debt_1q',
    '0期前有利子負債': 'total_debt_0q',
    '5期前負債合計': 'total_liabilities_5q',
    '4期前負債合計': 'total_liabilities_4q',
    '3期前負債合計': 'total_liabilities_3q',
    '2期前負債合計': 'total_liabilities_2q',
    '1期前負債合計': 'total_liabilities_1q',
    '0期前負債合計': 'total_liabilities_0q',
    '5期前純資産': 'net_assets_5q',
    '4期前純資産': 'net_assets_4q',
    '3期前純資産': 'net_assets_3q',
    '2期前純資産': 'net_assets_2q',
    '1期前純資産': 'net_assets_1q',
    '0期前純資産': 'net_assets_0q',
    '5期前株主資本': 'shareholders_equity_5q',
    '4期前株主資本': 'shareholders_equity_4q',
    '3期前株主資本': 'shareholders_equity_3q',
    '2期前株主資本': 'shareholders_equity_2q',
    '1期前株主資本': 'shareholders_equity_1q',
    '0期前株主資本': 'shareholders_equity_0q',
    '5期前少数株主資本': 'minority_interests_5q',
    '4期前少数株主資本': 'minority_interests_4q',
    '3期前少数株主資本': 'minority_interests_3q',
    '2期前少数株主資本': 'minority_interests_2q',
    '1期前少数株主資本': 'minority_interests_1q',
    '0期前少数株主資本': 'minority_interests_0q',
    '5期前土地再評価差額金': 'land_revaluation_5q',
    '4期前土地再評価差額金': 'land_revaluation_4q',
    '3期前土地再評価差額金': 'land_revaluation_3q',
    '2期前土地再評価差額金': 'land_revaluation_2q',
    '1期前土地再評価差額金': 'land_revaluation_1q',
    '0期前土地再評価差額金': 'land_revaluation_0q',
    '5期前その他有価証券評価差額金': 'securities_valuation_5q',
    '4期前その他有価証券評価差額金': 'securities_valuation_4q',
    '3期前その他有価証券評価差額金': 'securities_valuation_3q',
    '2期前その他有価証券評価差額金': 'securities_valuation_2q',
    '1期前その他有価証券評価差額金': 'securities_valuation_1q',
    '0期前その他有価証券評価差額金': 'securities_valuation_0q',
    '5期前為替換算調整勘定': 'forex_translation_5q',
    '4期前為替換算調整勘定': 'forex_translation_4q',
    '3期前為替換算調整勘定': 'forex_translation_3q',
    '2期前為替換算調整勘定': 'forex_translation_2q',
    '1期前為替換算調整勘定': 'forex_translation_1q',
    '0期前為替換算調整勘定': 'forex_translation_0q',
    '5期前繰延ヘッジ損益': 'deferred_hedge_5q',
    '4期前繰延ヘッジ損益': 'deferred_hedge_4q',
    '3期前繰延ヘッジ損益': 'deferred_hedge_3q',
    '2期前繰延ヘッジ損益': 'deferred_hedge_2q',
    '1期前繰延ヘッジ損益': 'deferred_hedge_1q',
    '0期前繰延ヘッジ損益': 'deferred_hedge_0q',
    '5期前年度末月日': 'fiscal_year_end_5q',
    '4期前年度末月日': 'fiscal_year_end_4q',
    '3期前年度末月日': 'fiscal_year_end_3q',
    '2期前年度末月日': 'fiscal_year_end_2q',
    '1期前年度末月日': 'fiscal_year_end_1q',
    '0期前年度末月日': 'fiscal_year_end_0q',
    '5期前のれん': 'goodwill_5q',
    '4期前のれん': 'goodwill_4q',
    '3期前のれん': 'goodwill_3q',
    '2期前のれん': 'goodwill_2q',
    '1期前のれん': 'goodwill_1q',
    '0期前のれん': 'goodwill_0q',
    '5YYYYMM': 'yyyymm_5q',
    '4YYYYMM': 'yyyymm_4q',
    '3YYYYMM': 'yyyymm_3q',
    '2YYYYMM': 'yyyymm_2q',
    '1YYYYMM': 'yyyymm_1q',
    '0YYYYMM': 'yyyymm_0q',
    '5Tax': 'tax_rate_5q',
    '4Tax': 'tax_rate_4q',
    '3Tax': 'tax_rate_3q',
    '2Tax': 'tax_rate_2q',
    '1Tax': 'tax_rate_1q',
    'NOPAT-4': 'nopat_4q',
    'NOPAT-3': 'nopat_3q',
    'NOPAT-2': 'nopat_2q',
    'NOPAT-1': 'nopat_1q',
    'NOPAT-0': 'nopat_0q',
    '余剰現預金-5': 'excess_cash_5q',
    '余剰現預金-4': 'excess_cash_4q',
    '余剰現預金-3': 'excess_cash_3q',
    '余剰現預金-2': 'excess_cash_2q',
    '余剰現預金-1': 'excess_cash_1q',
    '余剰現預金-0': 'excess_cash_0q',
    '非事業資産-5': 'non_operating_assets_5q',
    '非事業資産-4': 'non_operating_assets_4q',
    '非事業資産-3': 'non_operating_assets_3q',
    '非事業資産-2': 'non_operating_assets_2q',
    '非事業資産-1': 'non_operating_assets_1q',
    '非事業資産-0': 'non_operating_assets_0q',
    '有利子負債以外の流動負債-5': 'non_debt_current_liab_5q',
    '有利子負債以外の流動負債-4': 'non_debt_current_liab_4q',
    '有利子負債以外の流動負債-3': 'non_debt_current_liab_3q',
    '有利子負債以外の流動負債-2': 'non_debt_current_liab_2q',
    '有利子負債以外の流動負債-1': 'non_debt_current_liab_1q',
    '有利子負債以外の流動負債-0': 'non_debt_current_liab_0q',
    '投下資本-5': 'invested_capital_5q',
    '投下資本-4': 'invested_capital_4q',
    '投下資本-3': 'invested_capital_3q',
    '投下資本-2': 'invested_capital_2q',
    '投下資本-1': 'invested_capital_1q',
    '投下資本-0': 'invested_capital_0q',
    'ROIC-4': 'roic_4q',
    'ROIC-3': 'roic_3q',
    'ROIC-2': 'roic_2q',
    'ROIC-1': 'roic_1q',
    'ROIC-0': 'roic_0q',
    'ROIC+1': 'roic_plus1',
    'MAX': 'roic_max',
    'MAX-ROIC': 'max_minus_roic',
    '調整項目-5': 'adjustment_5q',
    '調整項目-4': 'adjustment_4q',
    '調整項目-3': 'adjustment_3q',
    '調整項目-2': 'adjustment_2q',
    '調整項目-1': 'adjustment_1q',
    '調整項目-0': 'adjustment_0q',
    'IC-5': 'ic_5q',
    'IC-4': 'ic_4q',
    'IC-3': 'ic_3q',
    'IC-2': 'ic_2q',
    'IC-1': 'ic_1q',
    'IC-0': 'ic_0q',
    'NW-5': 'nw_5q',
    'NW-4': 'nw_4q',
    'NW-3': 'nw_3q',
    'NW-2': 'nw_2q',
    'NW-1': 'nw_1q',
    'NW-0': 'nw_0q',
    'GW-5': 'gw_5q',
    'GW-4': 'gw_4q',
    'GW-3': 'gw_3q',
    'GW-2': 'gw_2q',
    'GW-1': 'gw_1q',
    'GW-0': 'gw_0q',
    '売上高-4': 'sales_4q',
    '売上高-3': 'sales_3q',
    '売上高-2': 'sales_2q',
    '売上高-1': 'sales_1q',
    '売上高-0': 'sales_0q',
    '売上高+1': 'sales_plus1',
    'ave4QTR_IC/Sales+1': 'avg_4qtr_ic_sales_plus1',
    'ave4QTR_NW/Sales+1': 'avg_4qtr_nw_sales_plus1',
    'ave4QTR_GW/Sales+1': 'avg_4qtr_gw_sales_plus1',
    'TEST': 'test',
    'TEST1': 'test1',
    'TEST2': 'test2',
    'TEST3': 'test3',
    'check': 'check_flag',
    'WACC8.jpr_num': 'wacc8_jpr_num'
}

def get_timestamp_from_trading_sheet(wb):
    """Get the timestamp from trading!D2"""
    try:
        if 'trading' in wb.sheetnames:
            ws_trading = wb['trading']
            timestamp_value = ws_trading['D2'].value
            if isinstance(timestamp_value, datetime):
                return timestamp_value.date()
            elif timestamp_value:
                # Try to parse as string if not datetime
                return datetime.strptime(str(timestamp_value), '%Y-%m-%d').date()
        return datetime.now().date()  # Fallback to today
    except Exception as e:
        print(f"Warning: Could not get timestamp from trading!D2: {e}")
        return datetime.now().date()

def archive_to_history(conn, data_date):
    """Archive current data to history table before importing new data"""
    cursor = conn.cursor()
    try:
        # Check if data exists for this date in history
        cursor.execute(
            "SELECT COUNT(*) FROM excel.quarterly_roic_history WHERE snapshot_date = %s",
            (data_date,)
        )
        exists = cursor.fetchone()[0] > 0

        if not exists:
            # Archive current data to history
            cursor.execute("""
                INSERT INTO excel.quarterly_roic_history (
                    snapshot_date, securities_code, company_name_jp,
                    cash_deposits_5q, cash_deposits_4q, cash_deposits_3q,
                    cash_deposits_2q, cash_deposits_1q, cash_deposits_0q,
                    short_term_securities_5q, short_term_securities_4q, short_term_securities_3q,
                    short_term_securities_2q, short_term_securities_1q, short_term_securities_0q,
                    trade_receivables_5q, trade_receivables_4q, trade_receivables_3q,
                    trade_receivables_2q, trade_receivables_1q, trade_receivables_0q,
                    inventory_5q, inventory_4q, inventory_3q,
                    inventory_2q, inventory_1q, inventory_0q,
                    current_assets_5q, current_assets_4q, current_assets_3q,
                    current_assets_2q, current_assets_1q, current_assets_0q,
                    tangible_assets_5q, tangible_assets_4q, tangible_assets_3q,
                    tangible_assets_2q, tangible_assets_1q, tangible_assets_0q,
                    depreciable_assets_5q, depreciable_assets_4q, depreciable_assets_3q,
                    depreciable_assets_2q, depreciable_assets_1q, depreciable_assets_0q,
                    land_5q, land_4q, land_3q, land_2q, land_1q, land_0q,
                    investment_securities_5q, investment_securities_4q, investment_securities_3q,
                    investment_securities_2q, investment_securities_1q, investment_securities_0q,
                    total_assets_5q, total_assets_4q, total_assets_3q,
                    total_assets_2q, total_assets_1q, total_assets_0q,
                    trade_payables_5q, trade_payables_4q, trade_payables_3q,
                    trade_payables_2q, trade_payables_1q, trade_payables_0q,
                    current_liabilities_5q, current_liabilities_4q, current_liabilities_3q,
                    current_liabilities_2q, current_liabilities_1q, current_liabilities_0q,
                    short_term_debt_5q, short_term_debt_4q, short_term_debt_3q,
                    short_term_debt_2q, short_term_debt_1q, short_term_debt_0q,
                    fixed_liabilities_5q, fixed_liabilities_4q, fixed_liabilities_3q,
                    fixed_liabilities_2q, fixed_liabilities_1q, fixed_liabilities_0q,
                    long_term_debt_5q, long_term_debt_4q, long_term_debt_3q,
                    long_term_debt_2q, long_term_debt_1q, long_term_debt_0q,
                    total_debt_5q, total_debt_4q, total_debt_3q,
                    total_debt_2q, total_debt_1q, total_debt_0q,
                    total_liabilities_5q, total_liabilities_4q, total_liabilities_3q,
                    total_liabilities_2q, total_liabilities_1q, total_liabilities_0q,
                    net_assets_5q, net_assets_4q, net_assets_3q,
                    net_assets_2q, net_assets_1q, net_assets_0q,
                    shareholders_equity_5q, shareholders_equity_4q, shareholders_equity_3q,
                    shareholders_equity_2q, shareholders_equity_1q, shareholders_equity_0q,
                    minority_interests_5q, minority_interests_4q, minority_interests_3q,
                    minority_interests_2q, minority_interests_1q, minority_interests_0q,
                    land_revaluation_5q, land_revaluation_4q, land_revaluation_3q,
                    land_revaluation_2q, land_revaluation_1q, land_revaluation_0q,
                    securities_valuation_5q, securities_valuation_4q, securities_valuation_3q,
                    securities_valuation_2q, securities_valuation_1q, securities_valuation_0q,
                    forex_translation_5q, forex_translation_4q, forex_translation_3q,
                    forex_translation_2q, forex_translation_1q, forex_translation_0q,
                    deferred_hedge_5q, deferred_hedge_4q, deferred_hedge_3q,
                    deferred_hedge_2q, deferred_hedge_1q, deferred_hedge_0q,
                    fiscal_year_end_5q, fiscal_year_end_4q, fiscal_year_end_3q,
                    fiscal_year_end_2q, fiscal_year_end_1q, fiscal_year_end_0q,
                    goodwill_5q, goodwill_4q, goodwill_3q,
                    goodwill_2q, goodwill_1q, goodwill_0q,
                    yyyymm_5q, yyyymm_4q, yyyymm_3q,
                    yyyymm_2q, yyyymm_1q, yyyymm_0q,
                    tax_rate_5q, tax_rate_4q, tax_rate_3q,
                    tax_rate_2q, tax_rate_1q,
                    nopat_4q, nopat_3q, nopat_2q, nopat_1q, nopat_0q,
                    excess_cash_5q, excess_cash_4q, excess_cash_3q,
                    excess_cash_2q, excess_cash_1q, excess_cash_0q,
                    non_operating_assets_5q, non_operating_assets_4q, non_operating_assets_3q,
                    non_operating_assets_2q, non_operating_assets_1q, non_operating_assets_0q,
                    non_debt_current_liab_5q, non_debt_current_liab_4q, non_debt_current_liab_3q,
                    non_debt_current_liab_2q, non_debt_current_liab_1q, non_debt_current_liab_0q,
                    invested_capital_5q, invested_capital_4q, invested_capital_3q,
                    invested_capital_2q, invested_capital_1q, invested_capital_0q,
                    roic_4q, roic_3q, roic_2q, roic_1q, roic_0q, roic_plus1,
                    roic_max, max_minus_roic,
                    adjustment_5q, adjustment_4q, adjustment_3q,
                    adjustment_2q, adjustment_1q, adjustment_0q,
                    ic_5q, ic_4q, ic_3q, ic_2q, ic_1q, ic_0q,
                    nw_5q, nw_4q, nw_3q, nw_2q, nw_1q, nw_0q,
                    gw_5q, gw_4q, gw_3q, gw_2q, gw_1q, gw_0q,
                    sales_4q, sales_3q, sales_2q, sales_1q, sales_0q, sales_plus1,
                    avg_4qtr_ic_sales_plus1, avg_4qtr_nw_sales_plus1, avg_4qtr_gw_sales_plus1,
                    test, test1, test2, test3, check_flag, wacc8_jpr_num
                )
                SELECT
                    %s, securities_code, company_name_jp,
                    cash_deposits_5q, cash_deposits_4q, cash_deposits_3q,
                    cash_deposits_2q, cash_deposits_1q, cash_deposits_0q,
                    short_term_securities_5q, short_term_securities_4q, short_term_securities_3q,
                    short_term_securities_2q, short_term_securities_1q, short_term_securities_0q,
                    trade_receivables_5q, trade_receivables_4q, trade_receivables_3q,
                    trade_receivables_2q, trade_receivables_1q, trade_receivables_0q,
                    inventory_5q, inventory_4q, inventory_3q,
                    inventory_2q, inventory_1q, inventory_0q,
                    current_assets_5q, current_assets_4q, current_assets_3q,
                    current_assets_2q, current_assets_1q, current_assets_0q,
                    tangible_assets_5q, tangible_assets_4q, tangible_assets_3q,
                    tangible_assets_2q, tangible_assets_1q, tangible_assets_0q,
                    depreciable_assets_5q, depreciable_assets_4q, depreciable_assets_3q,
                    depreciable_assets_2q, depreciable_assets_1q, depreciable_assets_0q,
                    land_5q, land_4q, land_3q, land_2q, land_1q, land_0q,
                    investment_securities_5q, investment_securities_4q, investment_securities_3q,
                    investment_securities_2q, investment_securities_1q, investment_securities_0q,
                    total_assets_5q, total_assets_4q, total_assets_3q,
                    total_assets_2q, total_assets_1q, total_assets_0q,
                    trade_payables_5q, trade_payables_4q, trade_payables_3q,
                    trade_payables_2q, trade_payables_1q, trade_payables_0q,
                    current_liabilities_5q, current_liabilities_4q, current_liabilities_3q,
                    current_liabilities_2q, current_liabilities_1q, current_liabilities_0q,
                    short_term_debt_5q, short_term_debt_4q, short_term_debt_3q,
                    short_term_debt_2q, short_term_debt_1q, short_term_debt_0q,
                    fixed_liabilities_5q, fixed_liabilities_4q, fixed_liabilities_3q,
                    fixed_liabilities_2q, fixed_liabilities_1q, fixed_liabilities_0q,
                    long_term_debt_5q, long_term_debt_4q, long_term_debt_3q,
                    long_term_debt_2q, long_term_debt_1q, long_term_debt_0q,
                    total_debt_5q, total_debt_4q, total_debt_3q,
                    total_debt_2q, total_debt_1q, total_debt_0q,
                    total_liabilities_5q, total_liabilities_4q, total_liabilities_3q,
                    total_liabilities_2q, total_liabilities_1q, total_liabilities_0q,
                    net_assets_5q, net_assets_4q, net_assets_3q,
                    net_assets_2q, net_assets_1q, net_assets_0q,
                    shareholders_equity_5q, shareholders_equity_4q, shareholders_equity_3q,
                    shareholders_equity_2q, shareholders_equity_1q, shareholders_equity_0q,
                    minority_interests_5q, minority_interests_4q, minority_interests_3q,
                    minority_interests_2q, minority_interests_1q, minority_interests_0q,
                    land_revaluation_5q, land_revaluation_4q, land_revaluation_3q,
                    land_revaluation_2q, land_revaluation_1q, land_revaluation_0q,
                    securities_valuation_5q, securities_valuation_4q, securities_valuation_3q,
                    securities_valuation_2q, securities_valuation_1q, securities_valuation_0q,
                    forex_translation_5q, forex_translation_4q, forex_translation_3q,
                    forex_translation_2q, forex_translation_1q, forex_translation_0q,
                    deferred_hedge_5q, deferred_hedge_4q, deferred_hedge_3q,
                    deferred_hedge_2q, deferred_hedge_1q, deferred_hedge_0q,
                    fiscal_year_end_5q, fiscal_year_end_4q, fiscal_year_end_3q,
                    fiscal_year_end_2q, fiscal_year_end_1q, fiscal_year_end_0q,
                    goodwill_5q, goodwill_4q, goodwill_3q,
                    goodwill_2q, goodwill_1q, goodwill_0q,
                    yyyymm_5q, yyyymm_4q, yyyymm_3q,
                    yyyymm_2q, yyyymm_1q, yyyymm_0q,
                    tax_rate_5q, tax_rate_4q, tax_rate_3q,
                    tax_rate_2q, tax_rate_1q,
                    nopat_4q, nopat_3q, nopat_2q, nopat_1q, nopat_0q,
                    excess_cash_5q, excess_cash_4q, excess_cash_3q,
                    excess_cash_2q, excess_cash_1q, excess_cash_0q,
                    non_operating_assets_5q, non_operating_assets_4q, non_operating_assets_3q,
                    non_operating_assets_2q, non_operating_assets_1q, non_operating_assets_0q,
                    non_debt_current_liab_5q, non_debt_current_liab_4q, non_debt_current_liab_3q,
                    non_debt_current_liab_2q, non_debt_current_liab_1q, non_debt_current_liab_0q,
                    invested_capital_5q, invested_capital_4q, invested_capital_3q,
                    invested_capital_2q, invested_capital_1q, invested_capital_0q,
                    roic_4q, roic_3q, roic_2q, roic_1q, roic_0q, roic_plus1,
                    roic_max, max_minus_roic,
                    adjustment_5q, adjustment_4q, adjustment_3q,
                    adjustment_2q, adjustment_1q, adjustment_0q,
                    ic_5q, ic_4q, ic_3q, ic_2q, ic_1q, ic_0q,
                    nw_5q, nw_4q, nw_3q, nw_2q, nw_1q, nw_0q,
                    gw_5q, gw_4q, gw_3q, gw_2q, gw_1q, gw_0q,
                    sales_4q, sales_3q, sales_2q, sales_1q, sales_0q, sales_plus1,
                    avg_4qtr_ic_sales_plus1, avg_4qtr_nw_sales_plus1, avg_4qtr_gw_sales_plus1,
                    test, test1, test2, test3, check_flag, wacc8_jpr_num
                FROM excel.quarterly_roic_data
            """, (data_date,))

            archived_count = cursor.rowcount
            conn.commit()
            print(f"Archived {archived_count} records to history with date {data_date}")
            return archived_count
        else:
            print(f"History already exists for date {data_date}, skipping archive")
            return 0

    except Exception as e:
        conn.rollback()
        print(f"Error archiving to history: {e}")
        return 0

def import_excel_data(file_path, archive_history=True, clear_current=True):
    """Import data from Excel file to PostgreSQL"""

    print(f"Opening Excel file: {file_path}")
    wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)

    # Get timestamp from trading!D2
    data_date = get_timestamp_from_trading_sheet(wb)
    print(f"Data date from trading!D2: {data_date}")

    # Get the data sheet
    if 'ROIC_P__2__QTR_org' not in wb.sheetnames:
        print("ERROR: ROIC_P__2__QTR_org sheet not found!")
        wb.close()
        return

    ws = wb['ROIC_P__2__QTR_org']
    print(f"Sheet dimensions: {ws.max_row} rows x {ws.max_column} columns")

    # Connect to database
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    try:
        # Archive current data to history if requested
        if archive_history:
            archive_to_history(conn, data_date)

        # Clear current data if requested
        if clear_current:
            cursor.execute("DELETE FROM excel.quarterly_roic_data")
            deleted_count = cursor.rowcount
            print(f"Deleted {deleted_count} records from current table")

        # Get headers from row 1
        headers = []
        for col_idx in range(1, min(246, ws.max_column + 1)):  # 245 columns
            cell_value = ws.cell(row=1, column=col_idx).value
            headers.append(str(cell_value) if cell_value else f"col_{col_idx}")

        print(f"Found {len(headers)} headers")

        # Prepare data for insertion
        rows_to_insert = []
        rows_processed = 0
        rows_skipped = 0

        # Process data rows (starting from row 2)
        for row_idx in range(2, ws.max_row + 1):
            # Get securities code
            code = ws.cell(row=row_idx, column=1).value
            if not code:
                rows_skipped += 1
                continue

            # Prepare row data
            row_data = {
                'securities_code': str(code),
                'data_date': data_date
            }

            # Process each column
            for col_idx in range(1, min(246, ws.max_column + 1)):
                header = headers[col_idx - 1]
                cell_value = ws.cell(row=row_idx, column=col_idx).value

                # Map header to database column
                if header in COLUMN_MAPPING:
                    db_column = COLUMN_MAPPING[header]

                    # Handle different data types
                    if cell_value is not None:
                        if 'fiscal_year_end' in db_column:
                            # Handle date columns
                            if isinstance(cell_value, datetime):
                                row_data[db_column] = cell_value.date()
                            else:
                                row_data[db_column] = None
                        elif isinstance(cell_value, (int, float)):
                            row_data[db_column] = float(cell_value)
                        else:
                            row_data[db_column] = str(cell_value)
                    else:
                        row_data[db_column] = None

            rows_to_insert.append(row_data)
            rows_processed += 1

            # Batch insert every 100 rows
            if len(rows_to_insert) >= 100:
                insert_batch(cursor, rows_to_insert)
                print(f"Processed {rows_processed} rows...")
                rows_to_insert = []

        # Insert remaining rows
        if rows_to_insert:
            insert_batch(cursor, rows_to_insert)

        # Commit transaction
        conn.commit()

        print(f"\nImport completed successfully!")
        print(f"  - Rows processed: {rows_processed}")
        print(f"  - Rows skipped: {rows_skipped}")
        print(f"  - Data date: {data_date}")

        # Verify import
        cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_data")
        total_count = cursor.fetchone()[0]
        print(f"  - Total records in database: {total_count}")

    except Exception as e:
        conn.rollback()
        print(f"Error during import: {e}")
        import traceback
        traceback.print_exc()

    finally:
        cursor.close()
        conn.close()
        wb.close()

def insert_batch(cursor, rows):
    """Insert a batch of rows into the database"""
    if not rows:
        return

    # Get all columns from first row
    columns = list(rows[0].keys())

    # Build INSERT query
    query = f"""
        INSERT INTO excel.quarterly_roic_data ({', '.join(columns)})
        VALUES ({', '.join(['%s'] * len(columns))})
        ON CONFLICT (securities_code, data_date) DO UPDATE SET
        {', '.join([f"{col} = EXCLUDED.{col}" for col in columns if col not in ['securities_code', 'data_date']])}
    """

    # Prepare data tuples
    data = []
    for row in rows:
        data.append(tuple(row.get(col) for col in columns))

    # Execute batch insert
    execute_batch(cursor, query, data, page_size=100)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Import Quarterly ROIC data from Excel to PostgreSQL')
    parser.add_argument('--no-archive', action='store_true', help='Skip archiving to history')
    parser.add_argument('--no-clear', action='store_true', help='Do not clear current data')
    parser.add_argument('--file', default=EXCEL_FILE, help='Path to Excel file')

    args = parser.parse_args()

    print("=" * 80)
    print("Quarterly ROIC Data Import")
    print("=" * 80)

    import_excel_data(
        file_path=args.file,
        archive_history=not args.no_archive,
        clear_current=not args.no_clear
    )

if __name__ == "__main__":
    main()