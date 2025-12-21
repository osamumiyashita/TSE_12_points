#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to check how many companies are downloaded in the EDINET database
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'EDINET'))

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
        # Get count of unique companies
        query = '''
            SELECT COUNT(DISTINCT edinet_code) as company_count,
                   COUNT(*) as total_records,
                   COUNT(DISTINCT doc_id) as unique_documents,
                   MIN(reporting_period_start) as earliest_period,
                   MAX(reporting_period_end) as latest_period
            FROM import_history
            WHERE status = 'completed'
        '''

        result = db.execute_query(query)
        if result and result[0][0] is not None:
            row = result[0]
            print("=" * 60)
            print("EDINET DATABASE STATISTICS")
            print("=" * 60)
            print(f'Unique companies (EDINET codes): {row[0]}')
            print(f'Total records imported: {row[1]}')
            print(f'Unique documents: {row[2]}')
            print(f'Earliest reporting period: {row[3]}')
            print(f'Latest reporting period: {row[4]}')
        else:
            print('No completed imports found in the database')

        # Get more detailed breakdown
        detail_query = '''
            SELECT company_name, edinet_code, COUNT(*) as doc_count
            FROM import_history
            WHERE status = 'completed'
            GROUP BY company_name, edinet_code
            ORDER BY doc_count DESC
            LIMIT 10
        '''

        detail_result = db.execute_query(detail_query)
        if detail_result:
            print("\n" + "=" * 60)
            print("TOP 10 COMPANIES BY DOCUMENT COUNT")
            print("=" * 60)
            for i, row in enumerate(detail_result, 1):
                print(f'{i:2d}. {row[0]:<40} ({row[1]}): {row[2]} documents')

        # Get count by status
        status_query = '''
            SELECT status, COUNT(DISTINCT edinet_code) as companies, COUNT(*) as records
            FROM import_history
            GROUP BY status
            ORDER BY status
        '''

        status_result = db.execute_query(status_query)
        if status_result:
            print("\n" + "=" * 60)
            print("BREAKDOWN BY STATUS")
            print("=" * 60)
            for row in status_result:
                print(f'{row[0]:<15}: {row[1]:>5} companies, {row[2]:>8} records')

    except Exception as e:
        print(f"Error querying database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()