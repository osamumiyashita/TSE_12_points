#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to check all tables in the EDINET database
"""

import sys
import os

# Import with correct filename format (using hyphens)
import importlib.util
spec = importlib.util.spec_from_file_location(
    'edinet_db',
    os.path.join(os.path.dirname(__file__), 'EDINET', 'database', 'claude_2025-10-15_edinet_postgresql_client.py')
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
EDINETDatabase = module.EDINETDatabaseClient

def main():
    # Create database connection
    db = EDINETDatabase()

    try:
        # Get all tables in the edinet schema
        query = '''
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        '''

        result = db.execute_query(query)
        print("=" * 60)
        print("TABLES IN EDINET DATABASE")
        print("=" * 60)
        if result:
            for row in result:
                table_name = row[0]
                print(f"\nTable: {table_name}")

                # Get row count for each table
                count_query = f'SELECT COUNT(*) FROM {table_name}'
                try:
                    count_result = db.execute_query(count_query)
                    if count_result:
                        print(f"  Rows: {count_result[0][0]}")
                except:
                    print("  Rows: Unable to count")

                # Get columns for each table
                col_query = f'''
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_name = '{table_name}'
                    ORDER BY ordinal_position
                    LIMIT 10
                '''
                col_result = db.execute_query(col_query)
                if col_result:
                    print("  Columns:")
                    for col in col_result[:5]:  # Show first 5 columns
                        print(f"    - {col[0]} ({col[1]})")
                    if len(col_result) > 5:
                        print(f"    ... and {len(col_result) - 5} more columns")
        else:
            print('No tables found in public schema')

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()