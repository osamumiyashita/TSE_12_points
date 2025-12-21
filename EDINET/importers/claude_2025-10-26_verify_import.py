#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify Import Results
インポート結果の確認

Check what was imported to the database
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

def verify_import():
    """Verify the import results"""

    print("=" * 80)
    print("EDINET Import Verification")
    print("=" * 80)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Check import_history
        print("\n📋 Recent Imports (import_history):")
        print("-" * 60)
        cursor.execute("""
            SELECT file_name, edinet_code, securities_code,
                   fiscal_year_end, records_imported, status, import_date
            FROM import_history
            WHERE import_type = 'securities_report'
            ORDER BY import_date DESC
            LIMIT 5
        """)

        imports = cursor.fetchall()
        for row in imports:
            print(f"File: {row[0]}")
            print(f"  EDINET: {row[1]}, Securities: {row[2]}")
            print(f"  Fiscal Year: {row[3]}, Records: {row[4]}, Status: {row[5]}")
            print(f"  Import Date: {row[6]}")
            print()

        # Check financial_reports for E00012
        print("\n📊 Sample Data for E00012 (just imported):")
        print("-" * 60)
        cursor.execute("""
            SELECT element_id, element_name_jp, value, unit_type, period_label_jp
            FROM financial_reports
            WHERE edinet_code = 'E00012'
            AND element_id LIKE '%NetSales%'
            ORDER BY fiscal_year_end DESC
            LIMIT 10
        """)

        sales_data = cursor.fetchall()
        if sales_data:
            print("Sales-related elements:")
            for row in sales_data:
                print(f"  {row[0][:50]:50} | {row[1][:30]:30} | {row[2]:>15} | {row[3]:10} | {row[4]}")
        else:
            print("No sales data found")

        # Get summary statistics
        print("\n📈 Database Summary:")
        print("-" * 60)

        # Total companies
        cursor.execute("SELECT COUNT(DISTINCT edinet_code) FROM edinet_master")
        companies = cursor.fetchone()[0]
        print(f"Total companies in edinet_master: {companies}")

        # Total financial records
        cursor.execute("SELECT COUNT(*) FROM financial_reports")
        total_records = cursor.fetchone()[0]
        print(f"Total financial records: {total_records:,}")

        # Records for E00012
        cursor.execute("SELECT COUNT(*) FROM financial_reports WHERE edinet_code = 'E00012'")
        e00012_records = cursor.fetchone()[0]
        print(f"Records for E00012: {e00012_records:,}")

        # Unique elements for E00012
        cursor.execute("SELECT COUNT(DISTINCT element_id) FROM financial_reports WHERE edinet_code = 'E00012'")
        e00012_elements = cursor.fetchone()[0]
        print(f"Unique elements for E00012: {e00012_elements}")

        cursor.close()
        conn.close()

        print("\n" + "=" * 80)
        print("✅ Verification Complete")
        print("=" * 80)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_import()