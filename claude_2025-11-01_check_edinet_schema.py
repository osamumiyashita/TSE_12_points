#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick script to check EDINET database schema for company 2164
"""

import psycopg2
import sys
import io

# Set stdout encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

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

    print("=" * 60)
    print("EDINET Database Schema Check")
    print("=" * 60)

    # Check tables in edinet schema
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'edinet'
        ORDER BY table_name;
    """)

    tables = cursor.fetchall()
    print("\nTables in 'edinet' schema:")
    if tables:
        for table in tables:
            print(f"  - {table[0]}")
    else:
        print("  No tables found in 'edinet' schema")

    # Check all schemas
    cursor.execute("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
        ORDER BY table_schema, table_name;
    """)

    all_tables = cursor.fetchall()
    print("\nAll tables in database:")
    current_schema = None
    for schema, table in all_tables:
        if schema != current_schema:
            print(f"\n  Schema: {schema}")
            current_schema = schema
        print(f"    - {table}")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"\nError: {e}")
