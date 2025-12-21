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

cursor.execute("""
    SELECT column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = 'edinet' AND table_name = 'import_log'
    ORDER BY ordinal_position;
""")

print("Columns in edinet.import_log:")
for col_name, data_type in cursor.fetchall():
    print(f"  {col_name}: {data_type}")

cursor.close()
conn.close()
