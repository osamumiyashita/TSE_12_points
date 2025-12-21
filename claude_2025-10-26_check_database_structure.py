#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check EDINET Database Structure
データベース構造の確認

This script checks:
1. All existing tables
2. Table columns and types
3. Row counts
4. Triggers and constraints

Created: 2025-10-26
"""

import psycopg2
import sys
import io
from tabulate import tabulate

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

def check_database_structure():
    """Check and display database structure"""

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✅ Connected to EDINET database\n")

        print("="*80)
        print("EDINET DATABASE STRUCTURE CHECK")
        print("="*80)

        # 1. List all tables
        print("\n📊 EXISTING TABLES:")
        print("-"*60)

        cursor.execute("""
            SELECT
                schemaname,
                tablename,
                tableowner
            FROM pg_tables
            WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
            ORDER BY schemaname, tablename;
        """)

        tables = cursor.fetchall()

        table_info = []
        for schema, table, owner in tables:
            # Get row count
            full_table_name = f"{schema}.{table}" if schema != 'public' else table
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {full_table_name}")
                row_count = cursor.fetchone()[0]
            except:
                row_count = "N/A"

            table_info.append([full_table_name, owner, f"{row_count:,}" if isinstance(row_count, int) else row_count])

        print(tabulate(table_info, headers=["Table Name", "Owner", "Row Count"], tablefmt="grid"))

        # 2. Check main tables in detail
        print("\n📋 TABLE STRUCTURES:")
        print("-"*60)

        main_tables = [
            'edinet_master',
            'financial_reports',
            'import_history',
            'edinet.financial_data',  # Check if exists in edinet schema
            'edinet.companies'  # Check if exists in edinet schema
        ]

        for table_name in main_tables:
            # Check if table exists
            if '.' in table_name:
                schema, table = table_name.split('.')
                check_query = """
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.tables
                        WHERE table_schema = %s AND table_name = %s
                    )
                """
                cursor.execute(check_query, (schema, table))
            else:
                check_query = """
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.tables
                        WHERE table_schema = 'public' AND table_name = %s
                    )
                """
                cursor.execute(check_query, (table_name,))

            exists = cursor.fetchone()[0]

            if not exists:
                print(f"\n❌ Table '{table_name}' does not exist")
                continue

            print(f"\n📌 Table: {table_name}")
            print("  Columns:")

            # Get column information
            if '.' in table_name:
                schema, table = table_name.split('.')
                cursor.execute("""
                    SELECT
                        column_name,
                        data_type,
                        character_maximum_length,
                        is_nullable,
                        column_default
                    FROM information_schema.columns
                    WHERE table_schema = %s AND table_name = %s
                    ORDER BY ordinal_position
                """, (schema, table))
            else:
                cursor.execute("""
                    SELECT
                        column_name,
                        data_type,
                        character_maximum_length,
                        is_nullable,
                        column_default
                    FROM information_schema.columns
                    WHERE table_schema = 'public' AND table_name = %s
                    ORDER BY ordinal_position
                """, (table_name,))

            columns = cursor.fetchall()

            col_info = []
            for col_name, data_type, max_length, nullable, default in columns:
                type_str = data_type
                if max_length:
                    type_str += f"({max_length})"
                nullable_str = "NULL" if nullable == 'YES' else "NOT NULL"
                default_str = str(default)[:20] if default else ""

                col_info.append([f"    {col_name}", type_str, nullable_str, default_str])

            print(tabulate(col_info, headers=["    Column", "Type", "Nullable", "Default"], tablefmt="simple"))

        # 3. Check for triggers
        print("\n🔧 DATABASE TRIGGERS:")
        print("-"*60)

        cursor.execute("""
            SELECT
                trigger_name,
                event_manipulation,
                event_object_table,
                action_statement
            FROM information_schema.triggers
            WHERE trigger_schema NOT IN ('pg_catalog', 'information_schema')
        """)

        triggers = cursor.fetchall()

        if triggers:
            for trigger_name, event, table, action in triggers:
                print(f"  ⚡ {trigger_name} on {table}")
                print(f"     Event: {event}")
                print(f"     Action: {action[:100]}..." if len(action) > 100 else f"     Action: {action}")
        else:
            print("  No triggers found")

        # 4. Check for the problematic trigger
        print("\n⚠️  CHECKING FOR PROBLEMATIC TRIGGER:")
        print("-"*60)

        cursor.execute("""
            SELECT tgname
            FROM pg_trigger
            WHERE tgname LIKE '%edinet_master%'
        """)

        problem_triggers = cursor.fetchall()

        if problem_triggers:
            print("  Found triggers related to edinet_master:")
            for trigger in problem_triggers:
                print(f"    - {trigger[0]}")

            print("\n  🔨 To fix, we need to drop or modify these triggers")
        else:
            print("  ✅ No problematic triggers found")

        # 5. Check constraints
        print("\n🔐 PRIMARY KEYS & CONSTRAINTS:")
        print("-"*60)

        cursor.execute("""
            SELECT
                tc.table_name,
                tc.constraint_name,
                tc.constraint_type
            FROM information_schema.table_constraints tc
            WHERE tc.table_schema = 'public'
            AND tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE')
            ORDER BY tc.table_name, tc.constraint_type;
        """)

        constraints = cursor.fetchall()

        for table, constraint, type in constraints:
            print(f"  {table}: {type} - {constraint}")

        cursor.close()
        conn.close()

        print("\n" + "="*80)
        print("✅ Database structure check completed")
        print("="*80)

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_database_structure()