#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

print("Sample data from import_log:")
cursor.execute("""
    SELECT company_code, file_path, import_status, completed_at
    FROM edinet.import_log
    ORDER BY completed_at DESC
    LIMIT 10;
""")

for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1][:50]} | {row[2]} | {row[3]}")

print()
print("Sample from target_companies:")
cursor.execute("""
    SELECT securities_code, edinet_code, company_name
    FROM edinet.target_companies
    WHERE edinet_code IS NOT NULL
    LIMIT 10;
""")

for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} | {row[2]}")

cursor.close()
conn.close()
