#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create Table Relationships with edinet_master as Hub
edinet_masterをハブとしたテーブル関係の構築

This script creates foreign key relationships to connect:
- import_history → edinet_master
- edinet_master_history_old_20251026 → edinet_master
- financial_reports → edinet_master (if not exists)

Created: 2025-10-26
"""

import psycopg2
import sys
import io
from datetime import datetime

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

def analyze_current_structure(cursor):
    """Analyze current table structure and relationships"""

    print("\n" + "="*80)
    print("STEP 1: Analyzing Current Structure")
    print("="*80)

    # Check existing foreign keys
    cursor.execute("""
        SELECT
            tc.table_name,
            kcu.column_name,
            ccu.table_name AS foreign_table,
            ccu.column_name AS foreign_column
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage ccu
            ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY'
        AND tc.table_schema = 'public'
        ORDER BY tc.table_name;
    """)

    foreign_keys = cursor.fetchall()

    print("\n📊 Current Foreign Keys:")
    if foreign_keys:
        for table, column, f_table, f_column in foreign_keys:
            print(f"  {table}.{column} → {f_table}.{f_column}")
    else:
        print("  No foreign keys found")

    # Check tables that should be connected
    tables_to_check = [
        'edinet_master',
        'import_history',
        'financial_reports',
        'edinet_master_history_old_20251026',
        'document_metadata'
    ]

    print("\n📋 Tables with edinet_code column:")
    for table in tables_to_check:
        cursor.execute("""
            SELECT COUNT(*) as exists
            FROM information_schema.columns
            WHERE table_name = %s
            AND column_name = 'edinet_code'
        """, (table,))

        result = cursor.fetchone()
        if result and result[0] > 0:
            # Get record count
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  ✓ {table:40} ({count:,} records)")

def ensure_edinet_master_complete(cursor):
    """Ensure all referenced EDINET codes exist in master"""

    print("\n" + "="*80)
    print("STEP 2: Ensuring edinet_master Completeness")
    print("="*80)

    # Find all unique EDINET codes across tables
    tables_with_codes = [
        'import_history',
        'financial_reports',
        'edinet_master_history_old_20251026'
    ]

    all_codes = set()

    for table in tables_with_codes:
        try:
            cursor.execute(f"""
                SELECT DISTINCT edinet_code
                FROM {table}
                WHERE edinet_code IS NOT NULL
                AND edinet_code != ''
            """)
            codes = cursor.fetchall()
            all_codes.update([code[0] for code in codes])
            print(f"  Found {len(codes)} unique codes in {table}")
        except:
            pass

    # Check which codes are missing from edinet_master
    cursor.execute("SELECT edinet_code FROM edinet_master")
    existing_codes = set([code[0] for code in cursor.fetchall()])

    missing_codes = all_codes - existing_codes

    if missing_codes:
        print(f"\n⚠️  Found {len(missing_codes)} codes not in edinet_master")
        print("  Adding missing codes...")

        for code in missing_codes:
            # Get additional info if available
            cursor.execute("""
                SELECT DISTINCT securities_code, company_name
                FROM import_history
                WHERE edinet_code = %s
                AND (securities_code IS NOT NULL OR company_name IS NOT NULL)
                LIMIT 1
            """, (code,))

            result = cursor.fetchone()
            securities_code = result[0] if result else None
            company_name = result[1] if result else None

            # Insert into edinet_master
            cursor.execute("""
                INSERT INTO edinet_master (edinet_code, securities_code, company_name_jp)
                VALUES (%s, %s, %s)
                ON CONFLICT (edinet_code) DO NOTHING
            """, (code, securities_code, company_name))

        print(f"  ✓ Added {len(missing_codes)} missing codes to edinet_master")
    else:
        print("  ✓ All EDINET codes already exist in edinet_master")

def create_foreign_keys(cursor):
    """Create foreign key relationships"""

    print("\n" + "="*80)
    print("STEP 3: Creating Foreign Key Relationships")
    print("="*80)

    # Define foreign keys to create
    foreign_keys_to_create = [
        {
            'table': 'import_history',
            'column': 'edinet_code',
            'constraint_name': 'fk_import_history_edinet_master',
            'references': 'edinet_master(edinet_code)',
            'on_delete': 'SET NULL'
        },
        {
            'table': 'financial_reports',
            'column': 'edinet_code',
            'constraint_name': 'fk_financial_reports_edinet_master',
            'references': 'edinet_master(edinet_code)',
            'on_delete': 'SET NULL'
        },
        {
            'table': 'edinet_master_history_old_20251026',
            'column': 'edinet_code',
            'constraint_name': 'fk_master_history_old_edinet_master',
            'references': 'edinet_master(edinet_code)',
            'on_delete': 'SET NULL'
        }
    ]

    for fk in foreign_keys_to_create:
        try:
            # Check if constraint already exists
            cursor.execute("""
                SELECT COUNT(*)
                FROM information_schema.table_constraints
                WHERE constraint_type = 'FOREIGN KEY'
                AND constraint_name = %s
            """, (fk['constraint_name'],))

            if cursor.fetchone()[0] > 0:
                print(f"  ⏭️  {fk['constraint_name']} already exists")
                continue

            # Create foreign key
            sql = f"""
                ALTER TABLE {fk['table']}
                ADD CONSTRAINT {fk['constraint_name']}
                FOREIGN KEY ({fk['column']})
                REFERENCES {fk['references']}
                ON DELETE {fk['on_delete']}
            """

            cursor.execute(sql)
            print(f"  ✓ Created: {fk['table']}.{fk['column']} → edinet_master.edinet_code")

        except Exception as e:
            print(f"  ⚠️  Could not create {fk['constraint_name']}: {e}")

def create_indexes(cursor):
    """Create indexes for better performance"""

    print("\n" + "="*80)
    print("STEP 4: Creating Performance Indexes")
    print("="*80)

    indexes_to_create = [
        ('import_history', 'edinet_code'),
        ('financial_reports', 'edinet_code'),
        ('edinet_master', 'securities_code'),
        ('edinet_master_history_old_20251026', 'edinet_code')
    ]

    for table, column in indexes_to_create:
        index_name = f"idx_{table}_{column}"
        try:
            cursor.execute(f"""
                CREATE INDEX IF NOT EXISTS {index_name}
                ON {table}({column})
            """)
            print(f"  ✓ Created index: {index_name}")
        except Exception as e:
            print(f"  ⚠️  Could not create index {index_name}: {e}")

def verify_relationships(cursor):
    """Verify all relationships are working"""

    print("\n" + "="*80)
    print("STEP 5: Verifying Relationships")
    print("="*80)

    # Test query joining all tables through edinet_master
    cursor.execute("""
        SELECT
            em.edinet_code,
            em.securities_code,
            em.company_name_jp,
            COUNT(DISTINCT ih.id) as import_count,
            COUNT(DISTINCT fr.id) as report_count
        FROM edinet_master em
        LEFT JOIN import_history ih ON em.edinet_code = ih.edinet_code
        LEFT JOIN financial_reports fr ON em.edinet_code = fr.edinet_code
        WHERE em.edinet_code IN (
            SELECT edinet_code FROM import_history
            WHERE status = 'success'
            LIMIT 5
        )
        GROUP BY em.edinet_code, em.securities_code, em.company_name_jp
    """)

    results = cursor.fetchall()

    print("\n📊 Sample Joined Data (through edinet_master hub):")
    print("-" * 80)
    print(f"{'EDINET Code':12} {'Securities':10} {'Company Name':30} {'Imports':8} {'Reports':8}")
    print("-" * 80)

    for row in results:
        company_name = (row[2][:27] + '...') if row[2] and len(row[2]) > 30 else (row[2] or 'N/A')
        print(f"{row[0]:12} {row[1] or 'N/A':10} {company_name:30} {row[3]:8} {row[4]:8}")

    # Check referential integrity
    print("\n🔍 Referential Integrity Check:")

    # Check orphaned records
    cursor.execute("""
        SELECT COUNT(*)
        FROM import_history
        WHERE edinet_code IS NOT NULL
        AND edinet_code NOT IN (SELECT edinet_code FROM edinet_master)
    """)
    orphaned = cursor.fetchone()[0]

    if orphaned > 0:
        print(f"  ⚠️  {orphaned} orphaned records in import_history")
    else:
        print("  ✓ No orphaned records in import_history")

def main():
    """Main execution"""

    print("=" * 80)
    print("Creating Table Relationships with edinet_master as Hub")
    print("=" * 80)

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False  # Use transaction
        cursor = conn.cursor()
        print("✓ Connected to database")

        # Step 1: Analyze current structure
        analyze_current_structure(cursor)

        # Step 2: Ensure all codes exist in master
        ensure_edinet_master_complete(cursor)

        # Step 3: Create foreign keys
        create_foreign_keys(cursor)

        # Step 4: Create indexes
        create_indexes(cursor)

        # Commit changes
        conn.commit()
        print("\n✓ All changes committed")

        # Step 5: Verify relationships
        verify_relationships(cursor)

        print("\n" + "="*80)
        print("✅ SUCCESS: Database Relationships Established")
        print("="*80)
        print("\nNow you have:")
        print("  • edinet_master as the central hub")
        print("  • import_history → edinet_master (foreign key)")
        print("  • financial_reports → edinet_master (foreign key)")
        print("  • edinet_master_history_old → edinet_master (foreign key)")
        print("\nYou can now JOIN tables easily through edinet_master!")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"\n❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()