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

print("Checking financial_data table...")
cursor.execute("""
    SELECT COUNT(*)
    FROM edinet.financial_data;
""")
count = cursor.fetchone()[0]
print(f"Total records in financial_data: {count}")

print("\nRecent imports:")
cursor.execute("""
    SELECT edinet_code, imported_at
    FROM edinet.financial_data
    ORDER BY imported_at DESC
    LIMIT 10;
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

cursor.close()
conn.close()
