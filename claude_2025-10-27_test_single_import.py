#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test import of a single company to see actual errors"""
import os
import sys
import io
import pandas as pd
import psycopg2
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
load_dotenv()

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

# Test with E00006 - one of the recently processed
test_code = "E00006"
test_folder = "1377_E00006_yuho_2025-08"

print("=" * 80)
print(f"Testing single import: {test_code}")
print("=" * 80)
print()

# Find CSV
folder_path = UNZIP_DIR / test_folder / "XBRL_TO_CSV"
csv_files = list(folder_path.glob("jpcrp*.csv"))
if not csv_files:
    print("No CSV files found!")
    sys.exit(1)

csv_path = max(csv_files, key=lambda f: f.stat().st_size)
print(f"CSV: {csv_path.name}")
print()

# Read CSV
df = pd.read_csv(csv_path, encoding='utf-16', sep='\t')
print(f"Total rows: {len(df)}")
print(f"Columns: {list(df.columns)}")
print()

# Show first 3 rows
print("First 3 rows:")
print(df.head(3))
print()

# Connect to database
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# Get company info
cursor.execute("SELECT company_name FROM edinet.target_companies WHERE edinet_code = %s", (test_code,))
company_name = cursor.fetchone()[0]

print(f"Company: {company_name}")
print()

# Prepare data (simplified version)
df.columns = ['element_id', 'element_name_jp', 'period_type', 'period_label_jp',
              'context_ref', 'unit_ref', 'unit_type', 'decimals', 'value'][:len(df.columns)]

df['edinet_code'] = test_code
df['company_name_jp'] = company_name
df['source_file'] = csv_path.name
df['period_label'] = df['period_label_jp']
df['unit_label'] = df['unit_type']
df['fiscal_year_end'] = pd.to_datetime('2025-05-31')
df['submission_date'] = pd.to_datetime('2025-08-25')
df['fiscal_year'] = 2025
df['value_numeric'] = df['value'].apply(lambda x: int(x) if x and x != '－' else None)
df['value_decimal'] = df['value'].apply(lambda x: float(x) if x and x != '－' else None)
df['import_timestamp'] = datetime.now()
df['last_updated'] = datetime.now()
df['data_category'] = None
df['data_subcategory'] = None
df['period_start_date'] = None

# Try to insert first 10 rows and show actual errors
print("Attempting to insert first 10 rows:")
print("=" * 80)
for i, row in df.head(10).iterrows():
    try:
        cursor.execute("""
            INSERT INTO edinet.financial_data (
                edinet_code, company_name_jp, source_file,
                element_id, element_name_jp,
                context_ref, period_label_jp, period_type, period_label,
                unit_ref, unit_label,
                value, value_numeric, value_decimal,
                fiscal_year, period_start_date, fiscal_year_end, submission_date,
                data_category, data_subcategory,
                import_timestamp, last_updated
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row['edinet_code'], row['company_name_jp'], row['source_file'],
            row['element_id'], row['element_name_jp'],
            row['context_ref'], row['period_label_jp'], row['period_type'], row['period_label'],
            row['unit_ref'], row['unit_label'],
            row['value'], row['value_numeric'], row['value_decimal'],
            row['fiscal_year'], row['period_start_date'], row['fiscal_year_end'], row['submission_date'],
            row['data_category'], row['data_subcategory'],
            row['import_timestamp'], row['last_updated']
        ))
        print(f"  Row {i+1}: ✓ SUCCESS")
    except Exception as e:
        print(f"  Row {i+1}: ✗ ERROR: {e}")
        conn.rollback()

conn.close()
