#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to test database connection directly with psycopg2
"""

import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    # Database connection parameters
    conn_params = {
        'host': os.getenv('POSTGRES_HOST', 'localhost'),
        'port': os.getenv('POSTGRES_PORT', 5432),
        'database': os.getenv('POSTGRES_DB', 'edinet'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'password')
    }

    print("=" * 60)
    print("DATABASE CONNECTION TEST")
    print("=" * 60)
    print(f"Host: {conn_params['host']}")
    print(f"Port: {conn_params['port']}")
    print(f"Database: {conn_params['database']}")
    print(f"User: {conn_params['user']}")

    try:
        # Connect to the database
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()
        print("\n[OK] Connected to database successfully!")

        # Check database version
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"\nPostgreSQL version: {version[0][:50]}...")

        # Get all tables
        cursor.execute("""
            SELECT schemaname, tablename
            FROM pg_tables
            WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
            ORDER BY schemaname, tablename
        """)
        tables = cursor.fetchall()

        if tables:
            print(f"\n{len(tables)} table(s) found:")
            for schema, table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table}")
                count = cursor.fetchone()[0]
                print(f"  {schema}.{table}: {count} rows")

                # For import_history, get more details
                if table == 'import_history':
                    cursor.execute(f"""
                        SELECT COUNT(DISTINCT edinet_code) as companies,
                               COUNT(DISTINCT doc_id) as documents,
                               COUNT(*) as total_rows
                        FROM {schema}.{table}
                    """)
                    stats = cursor.fetchone()
                    if stats and stats[0]:
                        print(f"    -> {stats[0]} unique companies")
                        print(f"    -> {stats[1]} unique documents")
        else:
            print("\nNo user tables found in the database.")

            # Check if database is newly created
            cursor.execute("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)
            public_tables = cursor.fetchone()[0]
            print(f"Tables in public schema: {public_tables}")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"\n[ERROR] Error: {e}")

if __name__ == "__main__":
    main()