#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test PostgreSQL Connection and Check Tables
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

def test_connection():
    """Test database connection and list tables"""

    print("=" * 60)
    print("Testing PostgreSQL Connection")
    print("=" * 60)

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✓ Successfully connected to database")

        # Check PostgreSQL version
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"PostgreSQL Version: {version[:50]}...")

        # List all tables
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)

        tables = cursor.fetchall()
        print(f"\nFound {len(tables)} tables in database:")
        for table in tables:
            print(f"  - {table[0]}")

        # Check for our target tables
        print("\n" + "=" * 60)
        print("Checking for migration candidates:")
        print("=" * 60)

        target_tables = ['import_log', 'edinet_master_history', 'import_history']
        for table_name in target_tables:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables
                    WHERE table_schema = 'public'
                    AND table_name = %s
                );
            """, (table_name,))

            exists = cursor.fetchone()[0]
            status = "✓ EXISTS" if exists else "✗ NOT FOUND"
            print(f"{table_name:25} : {status}")

            if exists:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                count = cursor.fetchone()[0]
                print(f"{'':25}   ({count} records)")

        cursor.close()
        conn.close()

        print("\n✓ Database is ready for migration")
        return True

    except psycopg2.OperationalError as e:
        print(f"\n✗ Cannot connect to PostgreSQL: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database 'edinet' exists")
        print("3. Username and password are correct")
        return False

    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)