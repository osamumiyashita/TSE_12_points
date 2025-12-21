#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to check the schema of the import_history table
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
        # Get table columns
        query = '''
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = 'import_history'
            ORDER BY ordinal_position
        '''

        result = db.execute_query(query)
        print("=" * 60)
        print("IMPORT_HISTORY TABLE SCHEMA")
        print("=" * 60)
        if result:
            for row in result:
                print(f'{row[0]:<30} {row[1]:<20}')
        else:
            print('Table import_history not found')

        # Check if table exists and has data
        check_query = '''
            SELECT COUNT(*) FROM import_history
        '''
        check_result = db.execute_query(check_query)
        if check_result:
            print(f"\nTotal rows in import_history: {check_result[0][0]}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()