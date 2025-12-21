#!/usr/bin/env python3
"""
Script to drop EDINET database views
Created: 2025-10-26
"""

import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def run_migration():
    """Execute the migration script to drop views"""

    # Read the migration SQL file
    sql_file = "EDINET/database/claude_2025-10-26_drop_views_migration.sql"

    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    # Database connection parameters
    conn_params = {
        'dbname': os.getenv('POSTGRES_DB', 'edinet'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'SecurePassword123!'),
        'host': os.getenv('POSTGRES_HOST', 'localhost'),
        'port': os.getenv('POSTGRES_PORT', '5432')
    }

    print("Connecting to database...")
    print(f"Host: {conn_params['host']}")
    print(f"Database: {conn_params['dbname']}")
    print(f"User: {conn_params['user']}")

    try:
        # Connect to database
        conn = psycopg2.connect(**conn_params)
        conn.autocommit = True
        cursor = conn.cursor()

        print("\nExecuting migration...")

        # Execute the SQL
        cursor.execute(sql_content)

        # Get any notices
        for notice in conn.notices:
            print(notice.strip())

        print("\n[SUCCESS] Migration completed successfully!")

        # Verify views are dropped
        cursor.execute("""
            SELECT table_name
            FROM information_schema.views
            WHERE table_schema = 'edinet'
            ORDER BY table_name
        """)

        remaining_views = cursor.fetchall()

        if remaining_views:
            print(f"\nRemaining views in edinet schema: {len(remaining_views)}")
            for view in remaining_views:
                print(f"  - {view[0]}")
        else:
            print("\n[SUCCESS] Confirmed: No views remain in edinet schema")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"\n[ERROR] Error during migration: {e}")
        raise

if __name__ == "__main__":
    run_migration()
