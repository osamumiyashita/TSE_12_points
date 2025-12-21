#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check import_log table structure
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

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print("Checking edinet.import_log structure:")
    print("-" * 60)

    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'edinet' AND table_name = 'import_log'
        ORDER BY ordinal_position
    """)

    columns = cursor.fetchall()

    if columns:
        print("Columns in edinet.import_log:")
        for col_name, data_type in columns:
            print(f"  - {col_name}: {data_type}")
    else:
        print("No columns found or table doesn't exist in edinet schema")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Error: {e}")