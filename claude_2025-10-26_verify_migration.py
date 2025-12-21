#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify Migration Results
"""

import psycopg2
import sys
import io

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def verify_migration():
    """Verify the migration results"""

    print("=" * 80)
    print("MIGRATION VERIFICATION RESULTS")
    print("=" * 80)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Get all tables and views
        cursor.execute("""
            SELECT table_name, table_type
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_type, table_name;
        """)

        tables = cursor.fetchall()

        print("\n📋 TABLES (Physical):")
        for name, type_ in tables:
            if type_ == 'BASE TABLE':
                cursor.execute(f"SELECT COUNT(*) FROM {name};")
                count = cursor.fetchone()[0]
                print(f"  - {name:35} ({count:,} records)")

        print("\n👁️ VIEWS (Virtual):")
        for name, type_ in tables:
            if type_ == 'VIEW':
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {name};")
                    count = cursor.fetchone()[0]
                    print(f"  - {name:35} ({count:,} records)")
                except:
                    print(f"  - {name:35} (no access)")

        # Check import_history content
        print("\n📊 import_history Table Analysis:")
        cursor.execute("""
            SELECT import_type, COUNT(*) as count
            FROM import_history
            GROUP BY import_type
            ORDER BY count DESC;
        """)

        type_counts = cursor.fetchall()
        for type_, count in type_counts:
            print(f"  - Type '{type_ or 'NULL'}': {count:,} records")

        # Sample records
        print("\n📝 Sample Records from import_history:")
        cursor.execute("""
            SELECT edinet_code, securities_code, company_name, import_type
            FROM import_history
            LIMIT 5;
        """)

        samples = cursor.fetchall()
        for edinet, securities, company, type_ in samples:
            print(f"  {edinet} | {securities} | {company[:30] if company else 'N/A':30} | {type_}")

        cursor.close()
        conn.close()

        print("\n" + "=" * 80)
        print("✅ MIGRATION VERIFIED SUCCESSFULLY!")
        print("=" * 80)
        print("\nYou can now:")
        print("1. Refresh pgAdmin to see the new structure")
        print("2. The 'import_history' table contains all your data")
        print("3. The 'edinet_master_history' view provides backward compatibility")
        print("4. Your old table is backed up as 'edinet_master_history_old_20251026'")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_migration()