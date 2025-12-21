#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test import to debug bigint issue
"""

import pandas as pd
import psycopg2
from datetime import datetime
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

print("Testing EDINET master import...")

# Connect to database
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# Read CSV
df = pd.read_csv(
    r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL\code\EdinetcodeDlInfo_2025-10-21.csv",
    encoding='cp932',
    encoding_errors='replace',
    skiprows=1,
    dtype=str,
    nrows=5  # Just 5 rows for testing
)

print(f"Read {len(df)} rows")
print("Data sample:")
print(df.head())

# Try inserting one row at a time to find the problematic one
for idx, row in df.iterrows():
    try:
        # Clean capital amount
        capital = row.iloc[4]
        if pd.notna(capital) and capital != '':
            try:
                capital = int(float(capital))
            except:
                capital = None
        else:
            capital = None

        # Clean securities code
        sec_code = row.iloc[11]
        if pd.notna(sec_code) and sec_code != '':
            sec_code = str(sec_code).split('.')[0][:5]
        else:
            sec_code = None

        # Clean corporate number
        corp_num = row.iloc[12]
        if pd.notna(corp_num) and corp_num != '':
            corp_num = str(corp_num).split('.')[0]
        else:
            corp_num = None

        print(f"\nRow {idx}:")
        print(f"  EDINET: {row.iloc[0]}")
        print(f"  Capital: {capital} (type: {type(capital)})")
        print(f"  Securities: {sec_code}")
        print(f"  Corp Num: {corp_num}")

        # Try to insert
        cursor.execute("""
            INSERT INTO edinet_master (
                edinet_code, submitter_type, listing_status, consolidation_flag,
                capital_amount, fiscal_year_end, company_name_jp, company_name_en,
                company_name_kana, address, industry_type, securities_code,
                corporate_number, download_date
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (edinet_code) DO NOTHING;
        """, (
            row.iloc[0], row.iloc[1], row.iloc[2], row.iloc[3],
            capital, row.iloc[5], row.iloc[6], row.iloc[7],
            row.iloc[8], row.iloc[9], row.iloc[10], sec_code,
            corp_num, '2025-10-21'
        ))
        conn.commit()
        print(f"  ✓ Inserted successfully")

    except Exception as e:
        print(f"  ✗ Error: {e}")
        conn.rollback()

cursor.close()
conn.close()
print("\nTest complete")