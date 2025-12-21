#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check database status for EDINET companies"""
import os
import sys
import io
import psycopg2
from dotenv import load_dotenv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
load_dotenv()

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

print("=" * 80)
print("Checking Database Status")
print("=" * 80)
print()

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# Total companies with EDINET codes
cursor.execute("""
    SELECT COUNT(*)
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
""")
total_with_edinet = cursor.fetchone()[0]
print(f"Total companies with EDINET codes: {total_with_edinet}")

# Companies with download dates
cursor.execute("""
    SELECT COUNT(*)
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
    AND last_download_date IS NOT NULL
""")
with_download_date = cursor.fetchone()[0]
print(f"Companies with download dates: {with_download_date}")

# Companies WITHOUT download dates (need import)
cursor.execute("""
    SELECT COUNT(*)
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
    AND last_download_date IS NULL
""")
without_download_date = cursor.fetchone()[0]
print(f"Companies WITHOUT download dates (need import): {without_download_date}")

print()
print("Sample companies WITHOUT download dates:")
cursor.execute("""
    SELECT edinet_code, securities_code, company_name
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
    AND last_download_date IS NULL
    ORDER BY edinet_code
    LIMIT 10
""")
for row in cursor.fetchall():
    print(f"  {row[0]} - {row[1]} - {row[2]}")

print()
print("Sample companies WITH download dates:")
cursor.execute("""
    SELECT edinet_code, securities_code, company_name, last_download_date
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
    AND last_download_date IS NOT NULL
    ORDER BY last_download_date DESC
    LIMIT 10
""")
for row in cursor.fetchall():
    print(f"  {row[0]} - {row[1]} - {row[2]} - {row[3]}")

cursor.close()
conn.close()

print()
print("=" * 80)
