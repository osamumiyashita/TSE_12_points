#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export specific items for company 2164:
- 現預金 (Cash and Deposits)
- 短期有価証券 (Short-term Securities)
- その他流動資産 (Other Current Assets)
- 有形固定資産 (Property, Plant and Equipment)
- のれん (Goodwill)
- 関係会社の投資を除く投資有価証券 (Investment Securities excluding investments in affiliates)
- その他資産 (Other Assets)
- 有利子負債以外の流動負債 (Current Liabilities excluding interest-bearing debt)
- 為替換算勘定 (Foreign Currency Translation Adjustment)
- ヘッジ損益 (Hedge Gain/Loss)
- 土地再評価額 (Land Revaluation)

If there is no item, then 0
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

# SQL Query for specific items with COALESCE to return 0 for missing items
SQL_QUERY = """
WITH specific_items AS (
    SELECT
        '現預金' as item_name_jp,
        'Cash and Deposits' as item_name_en,
        1 as sort_order
    UNION ALL SELECT '短期有価証券', 'Short-term Securities', 2
    UNION ALL SELECT 'その他流動資産', 'Other Current Assets', 3
    UNION ALL SELECT '有形固定資産', 'Property, Plant and Equipment', 4
    UNION ALL SELECT 'のれん', 'Goodwill', 5
    UNION ALL SELECT '関係会社の投資を除く投資有価証券', 'Investment Securities (excluding affiliates)', 6
    UNION ALL SELECT 'その他資産', 'Other Assets', 7
    UNION ALL SELECT '有利子負債以外の流動負債', 'Current Liabilities (excluding interest-bearing debt)', 8
    UNION ALL SELECT '為替換算勘定', 'Foreign Currency Translation Adjustment', 9
    UNION ALL SELECT 'ヘッジ損益', 'Hedge Gain/Loss', 10
    UNION ALL SELECT '土地再評価額', 'Land Revaluation', 11
),
financial_data AS (
    SELECT
        CASE
            -- 現預金 (Cash and Deposits)
            WHEN fr.element_id LIKE '%CashAndDeposits%'
                OR fr.element_id LIKE '%CashAndCashEquivalents%'
                THEN '現預金'

            -- 短期有価証券 (Short-term Securities)
            WHEN fr.element_id LIKE '%ShortTermInvestmentSecurities%'
                OR fr.element_id LIKE '%MarketableSecurities%'
                OR (fr.element_id LIKE '%Securities%' AND fr.element_id LIKE '%ShortTerm%')
                THEN '短期有価証券'

            -- その他流動資産 (Other Current Assets)
            WHEN fr.element_id LIKE '%OtherCurrentAssets%'
                THEN 'その他流動資産'

            -- 有形固定資産 (Property, Plant and Equipment)
            WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%'
                OR fr.element_id LIKE '%TangibleAssets%'
                THEN '有形固定資産'

            -- のれん (Goodwill)
            WHEN fr.element_id LIKE '%Goodwill%'
                THEN 'のれん'

            -- 投資有価証券 (Investment Securities)
            WHEN fr.element_id LIKE '%InvestmentSecurities%'
                AND fr.element_id NOT LIKE '%Affiliates%'
                AND fr.element_id NOT LIKE '%Subsidiaries%'
                THEN '関係会社の投資を除く投資有価証券'

            -- その他資産 (Other Assets)
            WHEN fr.element_id LIKE '%OtherAssets%'
                AND fr.element_id NOT LIKE '%Current%'
                THEN 'その他資産'

            -- 有利子負債以外の流動負債 (Current Liabilities excluding interest-bearing debt)
            WHEN (fr.element_id LIKE '%CurrentLiabilities%'
                OR fr.element_id LIKE '%AccountsPayable%'
                OR fr.element_id LIKE '%AccruedExpenses%')
                AND fr.element_id NOT LIKE '%Borrowing%'
                AND fr.element_id NOT LIKE '%Debt%'
                AND fr.element_id NOT LIKE '%Loan%'
                THEN '有利子負債以外の流動負債'

            -- 為替換算勘定 (Foreign Currency Translation Adjustment)
            WHEN fr.element_id LIKE '%ForeignCurrencyTranslation%'
                OR fr.element_id LIKE '%CurrencyTranslation%'
                THEN '為替換算勘定'

            -- ヘッジ損益 (Hedge Gain/Loss)
            WHEN fr.element_id LIKE '%Hedge%'
                AND (fr.element_id LIKE '%Gain%' OR fr.element_id LIKE '%Loss%')
                THEN 'ヘッジ損益'

            -- 土地再評価額 (Land Revaluation)
            WHEN fr.element_id LIKE '%LandRevaluation%'
                OR (fr.element_id LIKE '%Land%' AND fr.element_id LIKE '%Revaluation%')
                THEN '土地再評価額'

            ELSE NULL
        END as item_name_jp,

        fr.period_type,
        fr.value,
        fr.element_id,
        fr.element_name_jp

    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE em.securities_code = '2164'
      AND fr.period_type IN ('CurrentYearInstant_NonConsolidatedMember',
                             'Prior1YearInstant_NonConsolidatedMember')
)
SELECT
    si.item_name_jp as "項目名（日本語）",
    si.item_name_en as "Item Name (English)",
    COALESCE(
        MAX(CASE WHEN fd.period_type LIKE 'Prior1Year%' THEN fd.value END),
        '0'
    ) as "FY 2023-08-31",
    COALESCE(
        MAX(CASE WHEN fd.period_type LIKE 'CurrentYear%' THEN fd.value END),
        '0'
    ) as "FY 2024-08-31"
FROM specific_items si
LEFT JOIN financial_data fd ON si.item_name_jp = fd.item_name_jp
GROUP BY si.item_name_jp, si.item_name_en, si.sort_order
ORDER BY si.sort_order
"""

def main():
    """Export specific items for company 2164"""

    print("\n" + "="*80)
    print("  Company 2164 - Specific Items Export")
    print("  11 Items with 0 for missing data")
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
            print("Items Exported (11 items):")
            print("  1. 現預金 (Cash and Deposits)")
            print("  2. 短期有価証券 (Short-term Securities)")
            print("  3. その他流動資産 (Other Current Assets)")
            print("  4. 有形固定資産 (Property, Plant and Equipment)")
            print("  5. のれん (Goodwill)")
            print("  6. 関係会社の投資を除く投資有価証券 (Investment Securities)")
            print("  7. その他資産 (Other Assets)")
            print("  8. 有利子負債以外の流動負債 (Current Liabilities excl. debt)")
            print("  9. 為替換算勘定 (Foreign Currency Translation Adjustment)")
            print(" 10. ヘッジ損益 (Hedge Gain/Loss)")
            print(" 11. 土地再評価額 (Land Revaluation)")
            print()
            print("Note: Missing items are shown as 0")
            print()
        else:
            print("\nExport failed")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
