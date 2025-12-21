#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper script to export company 2164 PL and BS data to Google Sheets
"""

import sys
import os

# Change to postgres_sheets_integration directory
os.chdir('postgres_sheets_integration')

# Add to path
sys.path.insert(0, '.')

# Import the exporter - use exec instead
import importlib.util
spec = importlib.util.spec_from_file_location("exporter", "./claude_2025-11-01_variable_sql_to_sheets.py")
exporter_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter_module)
VariableSQLToSheets = exporter_module.VariableSQLToSheets

# SQL query for company 2164 PL and BS data
SQL_QUERY = """
SELECT
    em.securities_code,
    em.company_name_jp,
    em.fiscal_year_end,
    fr.element_id,
    fr.element_name_jp,
    fr.period_type,
    fr.period_label_jp,
    fr.value,
    fr.unit_ref,
    fr.decimals,
    CASE
        WHEN fr.element_id LIKE '%NetSales%' OR fr.element_id LIKE '%Revenue%' THEN '1_PL_Revenue'
        WHEN fr.element_id LIKE '%CostOfSales%' OR fr.element_id LIKE '%CostOfGoods%' THEN '2_PL_CostOfSales'
        WHEN fr.element_id LIKE '%GrossProfit%' THEN '3_PL_GrossProfit'
        WHEN fr.element_id LIKE '%SellingGeneral%' THEN '4_PL_SGA'
        WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN '5_PL_OperatingProfit'
        WHEN fr.element_id LIKE '%OrdinaryIncome%' OR fr.element_id LIKE '%OrdinaryProfit%' THEN '6_PL_OrdinaryIncome'
        WHEN fr.element_id LIKE '%ProfitLoss%' OR fr.element_id LIKE '%NetIncome%' THEN '7_PL_NetIncome'
        WHEN fr.element_id LIKE '%TotalAssets%' THEN 'A1_BS_TotalAssets'
        WHEN fr.element_id LIKE '%CurrentAssets%' THEN 'A2_BS_CurrentAssets'
        WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN 'A3_BS_NoncurrentAssets'
        WHEN fr.element_id LIKE '%Cash%' THEN 'A4_BS_Cash'
        WHEN fr.element_id LIKE '%Receivable%' THEN 'A5_BS_Receivables'
        WHEN fr.element_id LIKE '%Inventor%' THEN 'A6_BS_Inventory'
        WHEN fr.element_id LIKE '%TotalLiabilities%' THEN 'L1_BS_TotalLiabilities'
        WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN 'L2_BS_CurrentLiabilities'
        WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN 'L3_BS_NoncurrentLiabilities'
        WHEN fr.element_id LIKE '%NetAssets%' OR fr.element_id LIKE '%Equity%' THEN 'E1_BS_NetAssets'
        WHEN fr.element_id LIKE '%CapitalStock%' THEN 'E2_BS_CapitalStock'
        WHEN fr.element_id LIKE '%RetainedEarnings%' THEN 'E3_BS_RetainedEarnings'
        ELSE 'Z_Other'
    END as statement_category
FROM public.financial_reports fr
JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
WHERE em.securities_code = '2164'
  AND fr.value IS NOT NULL
  AND fr.value <> ''
ORDER BY statement_category, fr.element_id, fr.period_type
"""

# Google Spreadsheet ID
SPREADSHEET_ID = '1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls'

def main():
    """Main execution"""
    print("\n" + "="*80)
    print("  Company 2164 PL & BS Export to Google Sheets")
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
            print("\n")
        else:
            print("\n❌ Export failed")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
