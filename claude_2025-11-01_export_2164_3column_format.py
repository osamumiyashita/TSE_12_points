#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export company 2164 financial statements in 3-column format:
English | Japanese | Value
"""

import os
import sys

# Change to postgres_sheets_integration directory first
os.chdir('postgres_sheets_integration')

# Import the exporter
import importlib.util
spec = importlib.util.spec_from_file_location("exporter", "./claude_2025-11-01_variable_sql_to_sheets.py")
exporter_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter_module)
VariableSQLToSheets = exporter_module.VariableSQLToSheets

SPREADSHEET_ID = '1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls'

# SQL Query for 3-column format: English | Japanese | Value
SQL_QUERY = """
SELECT
    -- English account name (derived from element_id)
    CASE
        -- Revenue items
        WHEN fr.element_id LIKE '%NetSales%' THEN 'Net Sales'
        WHEN fr.element_id LIKE '%OperatingRevenue%' THEN 'Operating Revenue'
        WHEN fr.element_id LIKE '%Revenue%' THEN 'Revenue'

        -- Cost and Expenses
        WHEN fr.element_id LIKE '%CostOfSales%' THEN 'Cost of Sales'
        WHEN fr.element_id LIKE '%CostOfGoodsSold%' THEN 'Cost of Goods Sold'
        WHEN fr.element_id LIKE '%SellingGeneralAndAdministrativeExpenses%' THEN 'SG&A Expenses'
        WHEN fr.element_id LIKE '%OperatingExpenses%' THEN 'Operating Expenses'

        -- Profit items
        WHEN fr.element_id LIKE '%GrossProfit%' THEN 'Gross Profit'
        WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN 'Operating Income'
        WHEN fr.element_id LIKE '%OrdinaryIncome%' OR fr.element_id LIKE '%OrdinaryProfit%' THEN 'Ordinary Income'
        WHEN fr.element_id LIKE '%ProfitLossAttributableToOwnersOfParent%' THEN 'Net Income (Attributable to Owners)'
        WHEN fr.element_id LIKE '%ProfitLoss%' THEN 'Profit/Loss'
        WHEN fr.element_id LIKE '%NetIncome%' THEN 'Net Income'

        -- Assets
        WHEN fr.element_id LIKE '%TotalAssets%' THEN 'Total Assets'
        WHEN fr.element_id LIKE '%CurrentAssets%' THEN 'Current Assets'
        WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN 'Non-current Assets'
        WHEN fr.element_id LIKE '%CashAndDeposits%' THEN 'Cash and Deposits'
        WHEN fr.element_id LIKE '%CashAndCashEquivalents%' THEN 'Cash and Cash Equivalents'
        WHEN fr.element_id LIKE '%NotesAndAccountsReceivableTrade%' THEN 'Trade Receivables'
        WHEN fr.element_id LIKE '%AccountsReceivable%' THEN 'Accounts Receivable'
        WHEN fr.element_id LIKE '%Inventories%' OR fr.element_id LIKE '%Inventory%' THEN 'Inventories'
        WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%' THEN 'Property, Plant and Equipment'
        WHEN fr.element_id LIKE '%IntangibleAssets%' THEN 'Intangible Assets'

        -- Liabilities
        WHEN fr.element_id LIKE '%TotalLiabilities%' THEN 'Total Liabilities'
        WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN 'Current Liabilities'
        WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN 'Non-current Liabilities'
        WHEN fr.element_id LIKE '%NotesAndAccountsPayableTrade%' THEN 'Trade Payables'
        WHEN fr.element_id LIKE '%AccountsPayable%' THEN 'Accounts Payable'
        WHEN fr.element_id LIKE '%ShortTermBorrowings%' THEN 'Short-term Borrowings'
        WHEN fr.element_id LIKE '%LongTermBorrowings%' THEN 'Long-term Borrowings'

        -- Net Assets / Equity
        WHEN fr.element_id LIKE '%TotalNetAssets%' OR fr.element_id LIKE '%NetAssets%' THEN 'Total Net Assets'
        WHEN fr.element_id LIKE '%ShareholdersEquity%' OR fr.element_id LIKE '%Equity%' THEN 'Shareholders Equity'
        WHEN fr.element_id LIKE '%CapitalStock%' THEN 'Capital Stock'
        WHEN fr.element_id LIKE '%CapitalSurplus%' THEN 'Capital Surplus'
        WHEN fr.element_id LIKE '%RetainedEarnings%' THEN 'Retained Earnings'

        ELSE fr.element_id
    END as account_name_english,

    -- Japanese account name (from data)
    fr.element_name_jp as account_name_japanese,

    -- Value
    fr.value,

    -- Additional context columns
    em.fiscal_year_end,
    fr.period_label_jp,
    fr.unit_ref,

    -- Statement category for sorting
    CASE
        WHEN fr.element_id LIKE '%Sales%' OR fr.element_id LIKE '%Revenue%' THEN '1_PL'
        WHEN fr.element_id LIKE '%Cost%' OR fr.element_id LIKE '%Expense%' THEN '2_PL'
        WHEN fr.element_id LIKE '%Profit%' OR fr.element_id LIKE '%Income%' OR fr.element_id LIKE '%Loss%' THEN '3_PL'
        WHEN fr.element_id LIKE '%Assets%' OR fr.element_id LIKE '%Cash%' OR fr.element_id LIKE '%Receivable%' OR fr.element_id LIKE '%Inventor%' THEN '4_BS_Assets'
        WHEN fr.element_id LIKE '%Liabilities%' OR fr.element_id LIKE '%Payable%' OR fr.element_id LIKE '%Borrowing%' THEN '5_BS_Liabilities'
        WHEN fr.element_id LIKE '%NetAssets%' OR fr.element_id LIKE '%Equity%' OR fr.element_id LIKE '%Capital%' OR fr.element_id LIKE '%Retained%' THEN '6_BS_NetAssets'
        ELSE '9_Other'
    END as statement_category

FROM public.financial_reports fr
JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
WHERE em.securities_code = '2164'
  AND fr.value IS NOT NULL
  AND fr.value <> ''
ORDER BY statement_category, fr.element_id, em.fiscal_year_end DESC
"""

def main():
    """Export in 3-column format"""

    print("\n" + "="*80)
    print("  Company 2164 - 3-Column Format Export")
    print("  English | Japanese | Value")
    print("="*80 + "\n")

    try:
        # Create exporter
        exporter = VariableSQLToSheets(SPREADSHEET_ID)

        # Export
        result = exporter.export(SQL_QUERY)

        if result:
            spreadsheet_url, sheet_name = result

            print("\n" + "="*80)
            print("✅ Export Completed Successfully!")
            print("="*80)
            print(f"\n📊 Google Sheets URL:")
            print(f"   {spreadsheet_url}")
            print(f"\n📋 Sheet Name:")
            print(f"   {sheet_name}")
            print()
            print("Format:")
            print("  Column 1: Account Name (English)")
            print("  Column 2: Account Name (Japanese)")
            print("  Column 3: Value")
            print("  Column 4: Fiscal Year End")
            print("  Column 5: Period Label")
            print("  Column 6: Unit (JPY, etc.)")
            print("  Column 7: Statement Category (for sorting/filtering)")
            print()
            print("Categories:")
            print("  • 1_PL - P/L Revenue")
            print("  • 2_PL - P/L Expenses")
            print("  • 3_PL - P/L Profit/Income")
            print("  • 4_BS_Assets - Balance Sheet Assets")
            print("  • 5_BS_Liabilities - Balance Sheet Liabilities")
            print("  • 6_BS_NetAssets - Balance Sheet Net Assets/Equity")
            print()
        else:
            print("\n❌ Export failed")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
