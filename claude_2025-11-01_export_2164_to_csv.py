#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export company 2164 PL and BS data to CSV
Alternative solution when Google Sheets permissions are not set
"""

import psycopg2
import csv
import sys
import io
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

def export_to_csv():
    """Export data to CSV file"""

    print("="*80)
    print("  Company 2164 PL & BS Export to CSV")
    print("="*80)
    print()

    try:
        # Connect to database
        print("Connecting to database...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("Connected successfully")

        # Execute query
        print("\nExecuting SQL query...")
        cursor.execute(SQL_QUERY)

        # Get column names
        columns = [desc[0] for desc in cursor.description]

        # Get all rows
        rows = cursor.fetchall()

        print(f"Retrieved {len(rows)} rows x {len(columns)} columns")

        # Create CSV filename with timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
        filename = f"claude_2025-11-01_company_2164_PL_BS_{timestamp}.csv"

        # Write to CSV
        print(f"\nWriting to CSV file: {filename}")
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)

            # Write header
            writer.writerow(columns)

            # Write data rows
            for row in rows:
                writer.writerow(row)

        print(f"Successfully exported to: {filename}")
        print()
        print("="*80)
        print("  NEXT STEPS")
        print("="*80)
        print()
        print("1. Open the CSV file in Excel or Google Sheets")
        print("2. Or upload to Google Sheets:")
        print("   - Go to: https://docs.google.com/spreadsheets/d/1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls/edit")
        print("   - File > Import > Upload > Select file")
        print(f"   - Choose: {filename}")
        print()
        print("="*80)
        print()

        cursor.close()
        conn.close()

        return filename

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    export_to_csv()
