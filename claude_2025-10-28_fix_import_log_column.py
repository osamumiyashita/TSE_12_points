#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix edinet.import_log table column naming
Renames company_code to edinet_code since it stores E-prefixed codes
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

    print("=" * 80)
    print("FIXING edinet.import_log COLUMN NAMING")
    print("=" * 80)
    print()

    # 1. Check current column structure
    print("📊 Current column structure of edinet.import_log:")
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'edinet'
        AND table_name = 'import_log'
        ORDER BY ordinal_position
    """)

    columns = cursor.fetchall()
    for col_name, data_type in columns:
        print(f"  • {col_name}: {data_type}")

    print()

    # 2. Rename the column
    print("🔧 Renaming company_code to edinet_code...")

    cursor.execute("""
        ALTER TABLE edinet.import_log
        RENAME COLUMN company_code TO edinet_code
    """)

    conn.commit()
    print("  ✅ Column renamed successfully!")

    # 3. Verify the change
    print()
    print("📊 Updated column structure of edinet.import_log:")
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'edinet'
        AND table_name = 'import_log'
        ORDER BY ordinal_position
    """)

    columns = cursor.fetchall()
    for col_name, data_type in columns:
        if col_name == 'edinet_code':
            print(f"  • {col_name}: {data_type} ✅ FIXED!")
        else:
            print(f"  • {col_name}: {data_type}")

    # 4. Show sample data to confirm
    print()
    print("📋 Sample data to confirm correct naming:")
    cursor.execute("""
        SELECT edinet_code, file_path
        FROM edinet.import_log
        LIMIT 3
    """)

    for edinet_code, file_path in cursor.fetchall():
        dir_name = file_path.split('\\')[-2] if '\\' in file_path else file_path
        print(f"  edinet_code: {edinet_code} (from {dir_name})")

    cursor.close()
    conn.close()

    print()
    print("=" * 80)
    print("✅ DATABASE SCHEMA FIXED!")
    print("=" * 80)
    print()
    print("Summary:")
    print("  • Renamed: company_code → edinet_code in edinet.import_log")
    print("  • Reason: Column was storing E-prefixed EDINET codes, not company codes")
    print("  • Impact: Future imports will use correct column name")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    if conn:
        conn.rollback()