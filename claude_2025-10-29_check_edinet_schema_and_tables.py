#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check EDINET database schemas and tables to determine if edinet.edinet can be removed
Date: 2025-10-29
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import io

# Set UTF-8 encoding for stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database connection parameters
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

def execute_query(query, fetch_all=True):
    """Execute a query and return results"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            if fetch_all:
                return cursor.fetchall()
            else:
                return cursor.fetchone()
    except Exception as e:
        print(f"Error executing query: {e}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    print("=" * 80)
    print("EDINET DATABASE SCHEMA ANALYSIS")
    print("=" * 80)

    # 1. Count unique EDINET codes in public.financial_reports
    print("\n[1] Checking unique EDINET codes in public.financial_reports")
    print("-" * 60)

    query1 = """
    SELECT COUNT(DISTINCT edinet_code) AS unique_edinet_code_count
    FROM public.financial_reports;
    """

    result = execute_query(query1, fetch_all=False)
    if result:
        print(f"Unique EDINET codes in public.financial_reports: {result['unique_edinet_code_count']}")
    else:
        print("Table public.financial_reports might not exist or query failed")

    # 2. List all schemas in the database
    print("\n[2] All schemas in the database")
    print("-" * 60)

    query_schemas = """
    SELECT schema_name
    FROM information_schema.schemata
    WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast')
    ORDER BY schema_name;
    """

    schemas = execute_query(query_schemas)
    if schemas:
        for schema in schemas:
            print(f"  - {schema['schema_name']}")

    # 3. Check if 'edinet' schema exists
    print("\n[3] Checking for 'edinet' schema")
    print("-" * 60)

    query_edinet_schema = """
    SELECT schema_name
    FROM information_schema.schemata
    WHERE schema_name = 'edinet';
    """

    edinet_schema = execute_query(query_edinet_schema)
    if edinet_schema:
        print("[OK] Schema 'edinet' exists")

        # 4. List all tables in edinet schema
        print("\n[4] Tables in 'edinet' schema")
        print("-" * 60)

        query_edinet_tables = """
        SELECT table_name,
               pg_size_pretty(pg_total_relation_size('edinet.'||table_name)) as size
        FROM information_schema.tables
        WHERE table_schema = 'edinet'
        ORDER BY table_name;
        """

        edinet_tables = execute_query(query_edinet_tables)
        if edinet_tables:
            for table in edinet_tables:
                print(f"  - edinet.{table['table_name']} (Size: {table['size']})")

            # 5. Check if edinet.edinet table exists
            print("\n[5] Checking for 'edinet.edinet' table")
            print("-" * 60)

            query_edinet_edinet = """
            SELECT table_name,
                   pg_size_pretty(pg_total_relation_size('edinet.edinet')) as size
            FROM information_schema.tables
            WHERE table_schema = 'edinet' AND table_name = 'edinet';
            """

            edinet_edinet_table = execute_query(query_edinet_edinet)
            if edinet_edinet_table:
                print(f"[OK] Table 'edinet.edinet' exists (Size: {edinet_edinet_table[0]['size']})")

                # Get row count
                count_query = "SELECT COUNT(*) as row_count FROM edinet.edinet;"
                count_result = execute_query(count_query, fetch_all=False)
                if count_result:
                    print(f"  Row count: {count_result['row_count']}")

                # Get table structure
                print("\n  Table structure:")
                structure_query = """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'edinet' AND table_name = 'edinet'
                ORDER BY ordinal_position;
                """

                columns = execute_query(structure_query)
                if columns:
                    for col in columns:
                        nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
                        print(f"    - {col['column_name']}: {col['data_type']} {nullable}")

                # Check for foreign key references to this table
                print("\n[6] Checking for dependencies on 'edinet.edinet'")
                print("-" * 60)

                fk_query = """
                SELECT
                    tc.constraint_name,
                    tc.table_schema,
                    tc.table_name,
                    kcu.column_name,
                    ccu.table_schema AS foreign_table_schema,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM
                    information_schema.table_constraints AS tc
                    JOIN information_schema.key_column_usage AS kcu
                      ON tc.constraint_name = kcu.constraint_name
                      AND tc.table_schema = kcu.table_schema
                    JOIN information_schema.constraint_column_usage AS ccu
                      ON ccu.constraint_name = tc.constraint_name
                      AND ccu.table_schema = tc.table_schema
                WHERE
                    tc.constraint_type = 'FOREIGN KEY'
                    AND ccu.table_schema = 'edinet'
                    AND ccu.table_name = 'edinet';
                """

                dependencies = execute_query(fk_query)
                if dependencies:
                    print("[WARNING] Found foreign key dependencies:")
                    for dep in dependencies:
                        print(f"  - {dep['table_schema']}.{dep['table_name']}.{dep['column_name']} -> edinet.edinet.{dep['foreign_column_name']}")
                else:
                    print("[OK] No foreign key dependencies found on edinet.edinet")

                # Check for views depending on this table
                view_query = """
                SELECT DISTINCT
                    v.schemaname,
                    v.viewname
                FROM pg_views v
                WHERE v.definition ILIKE '%edinet.edinet%';
                """

                views = execute_query(view_query)
                if views:
                    print("\n[WARNING] Found views that reference edinet.edinet:")
                    for view in views:
                        print(f"  - {view['schemaname']}.{view['viewname']}")
                else:
                    print("[OK] No views depend on edinet.edinet")

            else:
                print("[NOT FOUND] Table 'edinet.edinet' does not exist")
        else:
            print("  No tables found in 'edinet' schema")
    else:
        print("[NOT FOUND] Schema 'edinet' does not exist")

    # 6. List all tables in public schema for comparison
    print("\n[7] Tables in 'public' schema (for reference)")
    print("-" * 60)

    query_public_tables = """
    SELECT table_name,
           pg_size_pretty(pg_total_relation_size('public.'||table_name)) as size
    FROM information_schema.tables
    WHERE table_schema = 'public'
    ORDER BY pg_total_relation_size('public.'||table_name) DESC
    LIMIT 10;
    """

    public_tables = execute_query(query_public_tables)
    if public_tables:
        for table in public_tables:
            print(f"  - public.{table['table_name']} (Size: {table['size']})")

    # Final recommendation
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()