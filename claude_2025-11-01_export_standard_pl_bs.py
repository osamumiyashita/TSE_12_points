#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export Standard P/L and B/S for company 2164 following Japanese GAAP
Based on: 有価証券報告書 財務諸表記載マニュアル.md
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

# Standard Japanese GAAP format SQL
SQL_QUERY = """
WITH financial_data AS (
    SELECT
        -- English account name following Japanese GAAP structure
        CASE
            -- Balance Sheet - Assets (資産の部)
            -- Current Assets (流動資産)
            WHEN fr.element_id LIKE '%CashAndDeposits%' THEN 'Cash and Deposits'
            WHEN fr.element_id LIKE '%CashAndCashEquivalents%' THEN 'Cash and Cash Equivalents'
            WHEN fr.element_id LIKE '%NotesAndAccountsReceivableTrade%' THEN 'Notes and Accounts Receivable - Trade'
            WHEN fr.element_id LIKE '%AccountsReceivableTrade%' THEN 'Accounts Receivable - Trade'
            WHEN fr.element_id LIKE '%Inventories%' OR fr.element_id LIKE '%Inventory%' THEN 'Inventories'
            WHEN fr.element_id LIKE '%CurrentAssets%' THEN 'Total Current Assets'

            -- Non-current Assets (固定資産)
            WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%' THEN 'Property, Plant and Equipment'
            WHEN fr.element_id LIKE '%IntangibleAssets%' THEN 'Intangible Assets'
            WHEN fr.element_id LIKE '%InvestmentsAndOtherAssets%' THEN 'Investments and Other Assets'
            WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN 'Total Non-current Assets'
            WHEN fr.element_id LIKE '%TotalAssets%' THEN 'Total Assets'

            -- Balance Sheet - Liabilities (負債の部)
            -- Current Liabilities (流動負債)
            WHEN fr.element_id LIKE '%NotesAndAccountsPayableTrade%' THEN 'Notes and Accounts Payable - Trade'
            WHEN fr.element_id LIKE '%AccountsPayableTrade%' THEN 'Accounts Payable - Trade'
            WHEN fr.element_id LIKE '%ShortTermBorrowings%' THEN 'Short-term Borrowings'
            WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN 'Total Current Liabilities'

            -- Non-current Liabilities (固定負債)
            WHEN fr.element_id LIKE '%LongTermBorrowings%' THEN 'Long-term Borrowings'
            WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN 'Total Non-current Liabilities'
            WHEN fr.element_id LIKE '%TotalLiabilities%' THEN 'Total Liabilities'

            -- Balance Sheet - Net Assets (純資産の部)
            WHEN fr.element_id LIKE '%CapitalStock%' THEN 'Capital Stock'
            WHEN fr.element_id LIKE '%CapitalSurplus%' THEN 'Capital Surplus'
            WHEN fr.element_id LIKE '%RetainedEarnings%' THEN 'Retained Earnings'
            WHEN fr.element_id LIKE '%TreasuryStock%' THEN 'Treasury Stock'
            WHEN fr.element_id LIKE '%ShareholdersEquity%' THEN 'Total Shareholders Equity'
            WHEN fr.element_id LIKE '%TotalNetAssets%' OR fr.element_id LIKE '%NetAssets%' THEN 'Total Net Assets'

            -- Profit & Loss - Revenue (収益)
            WHEN fr.element_id LIKE '%NetSales%' THEN 'Net Sales'
            WHEN fr.element_id LIKE '%OperatingRevenue%' THEN 'Operating Revenue'
            WHEN fr.element_id LIKE '%Revenue%' AND fr.element_id NOT LIKE '%Operating%' THEN 'Revenue'

            -- Profit & Loss - Cost and Expenses (費用)
            WHEN fr.element_id LIKE '%CostOfSales%' THEN 'Cost of Sales'
            WHEN fr.element_id LIKE '%CostOfGoodsSold%' THEN 'Cost of Goods Sold'
            WHEN fr.element_id LIKE '%GrossProfit%' THEN 'Gross Profit'
            WHEN fr.element_id LIKE '%SellingGeneralAndAdministrativeExpenses%' THEN 'Selling, General and Administrative Expenses'

            -- Profit & Loss - 5-Step Profit Calculation (段階利益)
            WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN 'Operating Income'
            WHEN fr.element_id LIKE '%NonOperatingIncome%' THEN 'Non-operating Income'
            WHEN fr.element_id LIKE '%NonOperatingExpenses%' THEN 'Non-operating Expenses'
            WHEN fr.element_id LIKE '%OrdinaryIncome%' OR fr.element_id LIKE '%OrdinaryProfit%' THEN 'Ordinary Income'
            WHEN fr.element_id LIKE '%ExtraordinaryIncome%' THEN 'Extraordinary Income'
            WHEN fr.element_id LIKE '%ExtraordinaryLosses%' THEN 'Extraordinary Losses'
            WHEN fr.element_id LIKE '%IncomeBeforeIncomeTaxes%' THEN 'Income Before Income Taxes'
            WHEN fr.element_id LIKE '%IncomeTaxes%' THEN 'Income Taxes'
            WHEN fr.element_id LIKE '%ProfitLossAttributableToOwnersOfParent%' THEN 'Profit (Loss) Attributable to Owners of Parent'
            WHEN fr.element_id LIKE '%ProfitLoss%' THEN 'Profit (Loss)'
            WHEN fr.element_id LIKE '%NetIncome%' THEN 'Net Income'

            ELSE fr.element_id
        END as english_item,

        fr.element_name_jp as japanese_item,
        fr.element_id,
        fr.period_type,
        em.fiscal_year_end,
        fr.value,
        fr.unit_ref,

        -- Statement classification and sorting
        CASE
            -- Balance Sheet - Assets (10-19)
            WHEN fr.element_id LIKE '%Cash%' THEN '11_BS_CurrentAssets_Cash'
            WHEN fr.element_id LIKE '%Receivable%' THEN '12_BS_CurrentAssets_Receivables'
            WHEN fr.element_id LIKE '%Inventor%' THEN '13_BS_CurrentAssets_Inventories'
            WHEN fr.element_id LIKE '%CurrentAssets%' THEN '14_BS_CurrentAssets_Total'
            WHEN fr.element_id LIKE '%PropertyPlant%' THEN '15_BS_NoncurrentAssets_PPE'
            WHEN fr.element_id LIKE '%IntangibleAssets%' THEN '16_BS_NoncurrentAssets_Intangible'
            WHEN fr.element_id LIKE '%Investments%' THEN '17_BS_NoncurrentAssets_Investments'
            WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN '18_BS_NoncurrentAssets_Total'
            WHEN fr.element_id LIKE '%TotalAssets%' THEN '19_BS_Assets_Total'

            -- Balance Sheet - Liabilities (20-29)
            WHEN fr.element_id LIKE '%Payable%' THEN '21_BS_CurrentLiabilities_Payables'
            WHEN fr.element_id LIKE '%ShortTerm%' THEN '22_BS_CurrentLiabilities_ShortTerm'
            WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN '23_BS_CurrentLiabilities_Total'
            WHEN fr.element_id LIKE '%LongTerm%' THEN '24_BS_NoncurrentLiabilities_LongTerm'
            WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN '25_BS_NoncurrentLiabilities_Total'
            WHEN fr.element_id LIKE '%TotalLiabilities%' THEN '26_BS_Liabilities_Total'

            -- Balance Sheet - Net Assets (30-39)
            WHEN fr.element_id LIKE '%CapitalStock%' THEN '31_BS_NetAssets_CapitalStock'
            WHEN fr.element_id LIKE '%CapitalSurplus%' THEN '32_BS_NetAssets_CapitalSurplus'
            WHEN fr.element_id LIKE '%RetainedEarnings%' THEN '33_BS_NetAssets_RetainedEarnings'
            WHEN fr.element_id LIKE '%Treasury%' THEN '34_BS_NetAssets_Treasury'
            WHEN fr.element_id LIKE '%ShareholdersEquity%' THEN '35_BS_NetAssets_ShareholdersEquity'
            WHEN fr.element_id LIKE '%NetAssets%' THEN '36_BS_NetAssets_Total'

            -- P/L - Revenue and Cost (40-49)
            WHEN fr.element_id LIKE '%NetSales%' OR fr.element_id LIKE '%OperatingRevenue%' THEN '41_PL_Revenue'
            WHEN fr.element_id LIKE '%CostOfSales%' OR fr.element_id LIKE '%CostOfGoods%' THEN '42_PL_CostOfSales'
            WHEN fr.element_id LIKE '%GrossProfit%' THEN '43_PL_GrossProfit'
            WHEN fr.element_id LIKE '%SellingGeneral%' THEN '44_PL_SGAExpenses'

            -- P/L - 5-Step Profit (50-59)
            WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN '51_PL_OperatingIncome'
            WHEN fr.element_id LIKE '%NonOperatingIncome%' THEN '52_PL_NonOperatingIncome'
            WHEN fr.element_id LIKE '%NonOperatingExpenses%' THEN '53_PL_NonOperatingExpenses'
            WHEN fr.element_id LIKE '%OrdinaryIncome%' OR fr.element_id LIKE '%OrdinaryProfit%' THEN '54_PL_OrdinaryIncome'
            WHEN fr.element_id LIKE '%ExtraordinaryIncome%' THEN '55_PL_ExtraordinaryIncome'
            WHEN fr.element_id LIKE '%ExtraordinaryLosses%' THEN '56_PL_ExtraordinaryLosses'
            WHEN fr.element_id LIKE '%IncomeBeforeIncomeTaxes%' THEN '57_PL_IncomeBeforeTax'
            WHEN fr.element_id LIKE '%IncomeTaxes%' THEN '58_PL_IncomeTaxes'
            WHEN fr.element_id LIKE '%ProfitLoss%' OR fr.element_id LIKE '%NetIncome%' THEN '59_PL_NetIncome'

            ELSE '99_Other'
        END as sort_category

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
    MAX(CASE WHEN period_type LIKE 'CurrentYear%' THEN value END) as "FY 2024-08-31",
    MAX(unit_ref) as "Unit"
FROM financial_data
WHERE sort_category <> '99_Other'
GROUP BY english_item, japanese_item, element_id, sort_category
HAVING MAX(CASE WHEN period_type LIKE 'Prior1Year%' THEN value END) IS NOT NULL
    OR MAX(CASE WHEN period_type LIKE 'CurrentYear%' THEN value END) IS NOT NULL
ORDER BY sort_category, english_item
"""

def main():
    """Export standard P/L and B/S following Japanese GAAP"""

    print("\n" + "="*80)
    print("  Standard P/L and B/S Export - Company 2164")
    print("  Following Japanese GAAP Format")
    print("="*80 + "\n")

    try:
        # Create exporter
        exporter = VariableSQLToSheets(SPREADSHEET_ID)

        # Export
        result = exporter.export(SQL_QUERY)

        if result:
            spreadsheet_url, sheet_name = result

            print("\n" + "="*80)
            print("Export Completed Successfully!")
            print("="*80)
            print(f"\nGoogle Sheets URL:")
            print(f"   {spreadsheet_url}")
            print(f"\nSheet Name:")
            print(f"   {sheet_name}")
            print()
            print("Format:")
            print("  Column 1: English Item")
            print("  Column 2: Japanese Item")
            print("  Column 3: FY 2023-08-31 (Previous Year)")
            print("  Column 4: FY 2024-08-31 (Current Year)")
            print("  Column 5: Unit (JPY, etc.)")
            print()
            print("Structure (Following Japanese GAAP):")
            print("  Balance Sheet:")
            print("    - Assets (Current Assets + Non-current Assets)")
            print("    - Liabilities (Current Liabilities + Non-current Liabilities)")
            print("    - Net Assets (Capital Stock + Surplus + Retained Earnings)")
            print()
            print("  Profit & Loss:")
            print("    - Net Sales")
            print("    - Cost of Sales")
            print("    - Gross Profit")
            print("    - SG&A Expenses")
            print("    - Operating Income")
            print("    - Ordinary Income")
            print("    - Net Income")
            print()
        else:
            print("\nExport failed")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
