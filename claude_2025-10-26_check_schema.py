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

print("=== financial_data table schema ===")
cursor.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_schema = 'edinet'
    AND table_name = 'financial_data'
    ORDER BY ordinal_position;
""")
for row in cursor.fetchall():
    print(f"  {row[0]:30} {row[1]:20} NULL={row[2]}")

print("\n=== Sample data ===")
cursor.execute("""
    SELECT *
    FROM edinet.financial_data
    LIMIT 3;
""")
rows = cursor.fetchall()
if rows:
    # Get column names
    colnames = [desc[0] for desc in cursor.description]
    print(f"Columns: {colnames}")
    for row in rows:
        print(f"  {row}")

cursor.close()
conn.close()
