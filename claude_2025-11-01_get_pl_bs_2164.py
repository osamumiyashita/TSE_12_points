#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Retrieve PL and BS data for company 2164 for FY ending 2025-08-31
"""

import psycopg2
import sys
import io
import pandas as pd
from datetime import datetime

# Set stdout encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def format_number(value_str):
    """Format numeric value with commas"""
    try:
        if not value_str or value_str == '':
            return 'N/A'
        # Try to convert to number and format
        num = float(value_str)
        if num >= 1000000:
            return f"{num:,.0f} (M: {num/1000000:,.1f})"
        else:
            return f"{num:,.0f}"
    except:
        return value_str

def get_pl_bs_data(company_code='2164', fiscal_year_end='2025-08-31'):
    """
    Retrieve P/L and B/S data for specified company and fiscal year
    """
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("=" * 80)
        print(f"Profit & Loss (PL) and Balance Sheet (BS) Data")
        print(f"Company Code: {company_code} | Fiscal Year End: {fiscal_year_end}")
        print("=" * 80)

        # First, check if company exists
        cursor.execute("""
            SELECT DISTINCT
                sec_code,
                filer_name,
                edinet_code,
                current_period_end_date
            FROM public.edinet_master
            WHERE sec_code = %s
            ORDER BY current_period_end_date DESC
            LIMIT 5
        """, (company_code,))

        companies = cursor.fetchall()
        if not companies:
            print(f"\nNo data found for company code {company_code}")
            return

        print(f"\nCompany Information:")
        for sec_code, name, edinet_code, period_end in companies:
            print(f"  Code: {sec_code} | {name} | EDINET: {edinet_code} | Period: {period_end}")

        # Get the EDINET code for the specific fiscal year
        cursor.execute("""
            SELECT edinet_code, filer_name
            FROM public.edinet_master
            WHERE sec_code = %s
            AND current_period_end_date = %s
            LIMIT 1
        """, (company_code, fiscal_year_end))

        result = cursor.fetchone()
        if not result:
            print(f"\nNo data found for fiscal year ending {fiscal_year_end}")
            print("Available fiscal years shown above.")
            return

        edinet_code, company_name = result
        print(f"\nRetrieving data for: {company_name} (EDINET: {edinet_code})")

        # ==============================================================
        # PROFIT & LOSS STATEMENT
        # ==============================================================
        print("\n" + "=" * 80)
        print("PROFIT & LOSS STATEMENT (損益計算書)")
        print("=" * 80)

        pl_elements = {
            'Revenue': ['jppfs_cor:NetSales', 'jpcrp_cor:RevenueIFRSSummaryOfBusinessResults', 'jppfs_cor:OperatingRevenue'],
            'Cost of Sales': ['jppfs_cor:CostOfSales', 'jppfs_cor:CostOfGoodsSold'],
            'Gross Profit': ['jppfs_cor:GrossProfit', 'jppfs_cor:GrossProfitLoss'],
            'SG&A Expenses': ['jppfs_cor:SellingGeneralAndAdministrativeExpenses'],
            'Operating Profit': ['jppfs_cor:OperatingIncome', 'jppfs_cor:OperatingProfit', 'jpcrp_cor:OperatingProfitIFRSSummaryOfBusinessResults'],
            'Ordinary Income': ['jppfs_cor:OrdinaryIncome', 'jppfs_cor:OrdinaryProfit'],
            'Net Income': ['jppfs_cor:ProfitLoss', 'jppfs_cor:NetIncome', 'jppfs_cor:ProfitLossAttributableToOwnersOfParent', 'jpcrp_cor:ProfitLossAttributableToOwnersOfParentIFRSSummaryOfBusinessResults']
        }

        for category, element_ids in pl_elements.items():
            placeholders = ','.join(['%s'] * len(element_ids))
            query = f"""
                SELECT
                    element_id,
                    element_name_jp,
                    value,
                    unit_ref,
                    period_type,
                    period_label_jp
                FROM public.financial_reports
                WHERE edinet_code = %s
                AND element_id IN ({placeholders})
                AND value IS NOT NULL
                AND value != ''
                LIMIT 1
            """
            cursor.execute(query, (edinet_code, *element_ids))
            result = cursor.fetchone()

            if result:
                elem_id, elem_name, value, unit, period_type, period_label = result
                formatted_value = format_number(value)
                print(f"\n{category}")
                print(f"  Japanese: {elem_name}")
                print(f"  Value: {formatted_value} {unit if unit else ''}")
                print(f"  Period: {period_label if period_label else period_type}")
            else:
                print(f"\n{category}: No data found")

        # ==============================================================
        # BALANCE SHEET
        # ==============================================================
        print("\n" + "=" * 80)
        print("BALANCE SHEET (貸借対照表)")
        print("=" * 80)

        bs_elements = {
            'Total Assets': ['jppfs_cor:TotalAssets', 'jpcrp_cor:TotalAssetsIFRSSummaryOfBusinessResults'],
            'Current Assets': ['jppfs_cor:CurrentAssets'],
            'Non-current Assets': ['jppfs_cor:NoncurrentAssets'],
            'Cash & Deposits': ['jppfs_cor:CashAndDeposits', 'jppfs_cor:CashAndCashEquivalents'],
            'Accounts Receivable': ['jppfs_cor:NotesAndAccountsReceivableTrade', 'jppfs_cor:TradeAndOtherReceivables'],
            'Inventory': ['jppfs_cor:Inventory', 'jppfs_cor:Inventories'],
            'Total Liabilities': ['jppfs_cor:TotalLiabilities', 'jppfs_cor:Liabilities'],
            'Current Liabilities': ['jppfs_cor:CurrentLiabilities'],
            'Non-current Liabilities': ['jppfs_cor:NoncurrentLiabilities'],
            'Net Assets': ['jppfs_cor:NetAssets', 'jppfs_cor:TotalNetAssets', 'jpcrp_cor:EquityAttributableToOwnersOfParentIFRSSummaryOfBusinessResults'],
            'Shareholders Equity': ['jppfs_cor:ShareholdersEquity'],
            'Capital Stock': ['jppfs_cor:CapitalStock'],
            'Retained Earnings': ['jppfs_cor:RetainedEarnings']
        }

        for category, element_ids in bs_elements.items():
            placeholders = ','.join(['%s'] * len(element_ids))
            query = f"""
                SELECT
                    element_id,
                    element_name_jp,
                    value,
                    unit_ref,
                    period_type,
                    period_label_jp
                FROM public.financial_reports
                WHERE edinet_code = %s
                AND element_id IN ({placeholders})
                AND value IS NOT NULL
                AND value != ''
                LIMIT 1
            """
            cursor.execute(query, (edinet_code, *element_ids))
            result = cursor.fetchone()

            if result:
                elem_id, elem_name, value, unit, period_type, period_label = result
                formatted_value = format_number(value)
                print(f"\n{category}")
                print(f"  Japanese: {elem_name}")
                print(f"  Value: {formatted_value} {unit if unit else ''}")
                print(f"  Period: {period_label if period_label else period_type}")
            else:
                print(f"\n{category}: No data found")

        # ==============================================================
        # KEY FINANCIAL RATIOS
        # ==============================================================
        print("\n" + "=" * 80)
        print("KEY FINANCIAL METRICS")
        print("=" * 80)

        # Try to calculate some basic ratios if data is available
        cursor.execute("""
            SELECT element_id, value
            FROM public.financial_reports
            WHERE edinet_code = %s
            AND element_id IN (
                'jppfs_cor:NetSales',
                'jppfs_cor:OperatingIncome',
                'jppfs_cor:ProfitLossAttributableToOwnersOfParent',
                'jppfs_cor:TotalAssets',
                'jppfs_cor:NetAssets'
            )
            AND value IS NOT NULL
            AND value != ''
        """, (edinet_code,))

        metrics = {}
        for elem_id, value in cursor.fetchall():
            try:
                metrics[elem_id] = float(value)
            except:
                pass

        # Calculate ratios
        if 'jppfs_cor:NetSales' in metrics and metrics['jppfs_cor:NetSales'] > 0:
            net_sales = metrics['jppfs_cor:NetSales']

            if 'jppfs_cor:OperatingIncome' in metrics:
                op_margin = (metrics['jppfs_cor:OperatingIncome'] / net_sales) * 100
                print(f"\nOperating Profit Margin: {op_margin:.2f}%")

            if 'jppfs_cor:ProfitLossAttributableToOwnersOfParent' in metrics:
                net_margin = (metrics['jppfs_cor:ProfitLossAttributableToOwnersOfParent'] / net_sales) * 100
                print(f"Net Profit Margin: {net_margin:.2f}%")

        if 'jppfs_cor:TotalAssets' in metrics and 'jppfs_cor:NetAssets' in metrics:
            if metrics['jppfs_cor:TotalAssets'] > 0:
                equity_ratio = (metrics['jppfs_cor:NetAssets'] / metrics['jppfs_cor:TotalAssets']) * 100
                print(f"Equity Ratio: {equity_ratio:.2f}%")

        cursor.close()
        conn.close()

        print("\n" + "=" * 80)
        print("Query completed successfully")
        print("=" * 80)

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Default values
    company_code = '2164'
    fiscal_year_end = '2025-08-31'

    # Allow command-line arguments
    if len(sys.argv) > 1:
        company_code = sys.argv[1]
    if len(sys.argv) > 2:
        fiscal_year_end = sys.argv[2]

    get_pl_bs_data(company_code, fiscal_year_end)
