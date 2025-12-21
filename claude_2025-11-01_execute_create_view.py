#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Execute CREATE VIEW for specific financial items
"""

import psycopg2
import os

# Read SQL file
sql_file = 'claude_2025-11-01_create_view_specific_items.sql'
with open(sql_file, 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Connect to database
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="edinet",
    user="postgres",
    password="SecurePassword123!"
)

try:
    cur = conn.cursor()

    print("Creating VIEW: v_specific_financial_items...")

    # Execute CREATE VIEW
    cur.execute(sql_content)
    conn.commit()

    print("VIEW created successfully!")

    # Test the view with company 2164
    print("\nTesting VIEW with company 2164...")
    cur.execute("""
        SELECT
            "EDINET_CODE",
            "Securities_Code",
            "Company_Name_JP",
            "Item_Name_JP",
            "Item_Name_EN",
            "Value",
            "Period_Type"
        FROM public.v_specific_financial_items
        WHERE "Securities_Code" = '2164'
        ORDER BY "Item_Name_JP", "Period_Type"
        LIMIT 20
    """)

    rows = cur.fetchall()

    print(f"\nFound {len(rows)} rows for company 2164:")
    print("-" * 120)
    print(f"{'Item JP':<30} {'Item EN':<40} {'Value':<15} {'Period'}")
    print("-" * 120)

    for row in rows:
        edinet_code, sec_code, company_jp, item_jp, item_en, value, period = row
        print(f"{item_jp:<30} {item_en:<40} {value:<15} {period}")

    # Count total rows in view
    cur.execute('SELECT COUNT(*) FROM public.v_specific_financial_items')
    total_count = cur.fetchone()[0]
    print(f"\nTotal rows in view: {total_count}")

    # Count companies covered
    cur.execute('SELECT COUNT(DISTINCT "Securities_Code") FROM public.v_specific_financial_items')
    company_count = cur.fetchone()[0]
    print(f"Total companies covered: {company_count}")

    # Count items covered
    cur.execute('SELECT COUNT(DISTINCT "Item_Name_JP") FROM public.v_specific_financial_items')
    item_count = cur.fetchone()[0]
    print(f"Total unique items: {item_count}")

    cur.close()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    conn.rollback()

finally:
    conn.close()

print("\nVIEW creation completed!")
print("\nUsage examples:")
print("  SELECT * FROM public.v_specific_financial_items WHERE \"Securities_Code\" = '2164';")
print("  SELECT * FROM public.v_specific_financial_items WHERE \"Item_Name_JP\" = '現預金';")
print("  SELECT * FROM public.v_specific_financial_items WHERE \"Period_Type\" LIKE 'CurrentYear%';")
