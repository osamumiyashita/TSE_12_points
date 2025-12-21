#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify the correct table name for financial data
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

    print("Checking all financial-related tables:")
    print("-" * 60)

    # Check all tables with 'financial' in name
    cursor.execute("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_name LIKE '%financial%'
        ORDER BY table_schema, table_name
    """)

    tables = cursor.fetchall()

    for schema, table in tables:
        full_name = f"{schema}.{table}"

        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {full_name}")
        count = cursor.fetchone()[0]

        print(f"\nTable: {full_name}")
        print(f"  Row count: {count:,}")

        # Get columns
        cursor.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name = %s
            ORDER BY ordinal_position
            LIMIT 10
        """, (schema, table))

        columns = cursor.fetchall()
        print("  First 10 columns:")
        for col_name, data_type in columns:
            print(f"    - {col_name}: {data_type}")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()