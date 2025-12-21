#!/usr/bin/env python3
"""
Check available tables in EDINET database

Author: Claude
Date: 2025-11-01
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

try:
    print("Connecting to EDINET database...")
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # List all tables
    print("\n[Available Tables]")
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)

    tables = cursor.fetchall()
    if tables:
        for table in tables:
            print(f"  - {table['table_name']}")
    else:
        print("  No tables found")

    print("\n" + "=" * 60)

    # For each table, show sample data
    for table in tables:
        table_name = table['table_name']
        print(f"\n[Table: {table_name}]")

        # Get column info
        cursor.execute(f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = '{table_name}'
            ORDER BY ordinal_position
        """)
        columns = cursor.fetchall()
        print("Columns:")
        for col in columns:
            print(f"  - {col['column_name']}: {col['data_type']}")

        # Get row count
        cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
        count = cursor.fetchone()['count']
        print(f"Row count: {count:,}")

        # Show sample data
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            rows = cursor.fetchall()
            df = pd.DataFrame(rows)
            print("\nSample data:")
            print(df.to_string())

        print("\n" + "=" * 60)

    cursor.close()
    conn.close()
    print("\nDatabase inspection completed successfully")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
