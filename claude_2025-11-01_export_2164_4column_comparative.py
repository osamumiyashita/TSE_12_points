#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export company 2164 in 4-column comparative format:
English Item | Japanese Item | FY 2023-08-31 | FY 2024-08-31
"""

import os
import sys

# Change to postgres_sheets_integration directory
os.chdir('postgres_sheets_integration')

# Import the exporter
import importlib.util
spec = importlib.util.spec_from_file_location("exporter", "./claude_2025-11-01_variable_sql_to_sheets.py")
exporter_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter_module)
VariableSQLToSheets = exporter_module.VariableSQLToSheets

SPREADSHEET_ID = '1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls'

# SQL Query for 4-column comparative format
SQL_QUERY = """
WITH financial_data AS (
    SELECT
        -- English account name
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
            WHEN fr.element_id LIKE '%ProfitLossAttributableToOwnersOfParent%' THEN 'Net Income'
            WHEN fr.element_id LIKE '%ProfitLoss%' THEN 'Profit/Loss'
            WHEN fr.element_id LIKE '%NetIncome%' THEN 'Net Income'

            -- Assets
            WHEN fr.element_id LIKE '%TotalAssets%' THEN 'Total Assets'
            WHEN fr.element_id LIKE '%CurrentAssets%' THEN 'Current Assets'
            WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN 'Non-current Assets'
            WHEN fr.element_id LIKE '%CashAndDeposits%' THEN 'Cash and Deposits'
            WHEN fr.element_id LIKE '%CashAndCashEquivalents%' THEN 'Cash and Cash Equivalents'
            WHEN fr.element_id LIKE '%NotesAndAccountsReceivableTrade%' THEN 'Trade Receivables'
            WHEN fr.element_id LIKE '%Receivable%' THEN 'Receivables'
            WHEN fr.element_id LIKE '%Inventories%' OR fr.element_id LIKE '%Inventory%' THEN 'Inventories'
            WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%' THEN 'Property, Plant and Equipment'
            WHEN fr.element_id LIKE '%IntangibleAssets%' THEN 'Intangible Assets'

            -- Liabilities
            WHEN fr.element_id LIKE '%TotalLiabilities%' THEN 'Total Liabilities'
            WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN 'Current Liabilities'
            WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN 'Non-current Liabilities'
            WHEN fr.element_id LIKE '%NotesAndAccountsPayableTrade%' THEN 'Trade Payables'
            WHEN fr.element_id LIKE '%Payable%' THEN 'Payables'
            WHEN fr.element_id LIKE '%ShortTermBorrowings%' THEN 'Short-term Borrowings'
            WHEN fr.element_id LIKE '%LongTermBorrowings%' THEN 'Long-term Borrowings'

            -- Net Assets / Equity
            WHEN fr.element_id LIKE '%TotalNetAssets%' OR fr.element_id LIKE '%NetAssets%' THEN 'Total Net Assets'
            WHEN fr.element_id LIKE '%ShareholdersEquity%' OR fr.element_id LIKE '%Equity%' THEN 'Shareholders Equity'
            WHEN fr.element_id LIKE '%CapitalStock%' THEN 'Capital Stock'
            WHEN fr.element_id LIKE '%CapitalSurplus%' THEN 'Capital Surplus'
            WHEN fr.element_id LIKE '%RetainedEarnings%' THEN 'Retained Earnings'

            ELSE fr.element_id
        END as english_item,

        fr.element_name_jp as japanese_item,
        fr.element_id,
        fr.period_type,
        em.fiscal_year_end,
        fr.value,

        -- Sorting order
        CASE
            WHEN fr.element_id LIKE '%Sales%' OR fr.element_id LIKE '%Revenue%' THEN '01'
            WHEN fr.element_id LIKE '%Cost%' THEN '02'
            WHEN fr.element_id LIKE '%Gross%' THEN '03'
            WHEN fr.element_id LIKE '%SellingGeneral%' THEN '04'
            WHEN fr.element_id LIKE '%Operating%' THEN '05'
            WHEN fr.element_id LIKE '%Ordinary%' THEN '06'
            WHEN fr.element_id LIKE '%Profit%' OR fr.element_id LIKE '%Income%' THEN '07'
            WHEN fr.element_id LIKE '%TotalAssets%' THEN '10'
            WHEN fr.element_id LIKE '%CurrentAssets%' THEN '11'
            WHEN fr.element_id LIKE '%Cash%' THEN '12'
            WHEN fr.element_id LIKE '%Receivable%' THEN '13'
            WHEN fr.element_id LIKE '%Inventor%' THEN '14'
            WHEN fr.element_id LIKE '%Noncurrent%' AND fr.element_id LIKE '%Assets%' THEN '15'
            WHEN fr.element_id LIKE '%TotalLiabilities%' THEN '20'
            WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN '21'
            WHEN fr.element_id LIKE '%Noncurrent%' AND fr.element_id LIKE '%Liabilities%' THEN '22'
            WHEN fr.element_id LIKE '%NetAssets%' OR fr.element_id LIKE '%Equity%' THEN '30'
            WHEN fr.element_id LIKE '%Capital%' THEN '31'
            WHEN fr.element_id LIKE '%Retained%' THEN '32'
            ELSE '99'
        END as sort_order

    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE em.securities_code = '2164'
      AND fr.value IS NOT NULL
      AND fr.value <> ''
      AND fr.period_type IN ('CurrentYearDuration_NonConsolidatedMember',
                             'CurrentYearInstant_NonConsolidatedMember',
                             'Prior1YearDuration_NonConsolidatedMember',
                             'Prior1YearInstant_NonConsolidatedMember')
)
SELECT
    english_item as "English Item",
    japanese_item as "Japanese Item",
    MAX(CASE WHEN period_type LIKE 'Prior1Year%' THEN value END) as "FY 2023-08-31",
    MAX(CASE WHEN period_type LIKE 'CurrentYear%' THEN value END) as "FY 2024-08-31"
FROM financial_data
GROUP BY english_item, japanese_item, element_id, sort_order
HAVING MAX(CASE WHEN period_type LIKE 'Prior1Year%' THEN value END) IS NOT NULL
    OR MAX(CASE WHEN period_type LIKE 'CurrentYear%' THEN value END) IS NOT NULL
ORDER BY sort_order, english_item
"""

def main():
    """Export in 4-column comparative format"""

    print("\n" + "="*80)
    print("  Company 2164 - 4-Column Comparative Format")
    print("  English | Japanese | FY 2023-08-31 | FY 2024-08-31")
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
            print("  Column 1: English Item")
            print("  Column 2: Japanese Item")
            print("  Column 3: FY 2023-08-31 (Previous Year)")
            print("  Column 4: FY 2024-08-31 (Current Year)")
            print()
            print("Data organized with:")
            print("  • P/L items first (Revenue → Expenses → Profit)")
            print("  • BS Assets second")
            print("  • BS Liabilities third")
            print("  • BS Net Assets/Equity fourth")
            print()
        else:
            print("\n❌ Export failed")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
