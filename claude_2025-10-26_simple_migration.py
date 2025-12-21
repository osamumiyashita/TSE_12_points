#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Migration Script - Create import_history table
This script creates the unified import_history table and migrates data from edinet_master_history
"""

import psycopg2
import sys
import io
from datetime import datetime
import json
from pathlib import Path

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Backup directory
BACKUP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\database_backups")
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

def run_migration():
    """Run the migration"""

    print("=" * 80)
    print("EDINET Database Migration - Creating import_history Table")
    print("=" * 80)

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False  # Use transaction
        cursor = conn.cursor()
        print("✓ Connected to database")

        # Step 1: Check current structure of edinet_master_history
        print("\n" + "=" * 60)
        print("STEP 1: Analyzing edinet_master_history structure...")
        print("=" * 60)

        cursor.execute("""
            SELECT column_name, data_type, character_maximum_length
            FROM information_schema.columns
            WHERE table_name = 'edinet_master_history'
            ORDER BY ordinal_position;
        """)

        columns = cursor.fetchall()
        print("Columns in edinet_master_history:")
        for col_name, data_type, max_len in columns:
            print(f"  - {col_name}: {data_type}" + (f"({max_len})" if max_len else ""))

        # Step 2: Backup edinet_master_history data
        print("\n" + "=" * 60)
        print("STEP 2: Backing up edinet_master_history...")
        print("=" * 60)

        cursor.execute("SELECT * FROM edinet_master_history;")
        rows = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description]

        # Convert to JSON-serializable format
        backup_data = []
        for row in rows:
            row_dict = {}
            for i, val in enumerate(row):
                if isinstance(val, datetime):
                    val = val.isoformat()
                row_dict[col_names[i]] = val
            backup_data.append(row_dict)

        # Save backup
        backup_file = BACKUP_DIR / f"edinet_master_history_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump({
                'table': 'edinet_master_history',
                'columns': col_names,
                'row_count': len(backup_data),
                'backup_date': datetime.now().isoformat(),
                'data': backup_data
            }, f, ensure_ascii=False, indent=2, default=str)

        print(f"✓ Backed up {len(backup_data)} records to {backup_file.name}")

        # Step 3: Create import_history table
        print("\n" + "=" * 60)
        print("STEP 3: Creating import_history table...")
        print("=" * 60)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS import_history (
                id SERIAL PRIMARY KEY,

                -- Import operation data
                file_name VARCHAR(255),
                import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                import_type VARCHAR(50),

                -- Company data
                edinet_code VARCHAR(10),
                securities_code VARCHAR(10),
                company_name VARCHAR(255),
                company_name_en VARCHAR(255),

                -- Document data
                doc_id VARCHAR(50),
                doc_type_code VARCHAR(10),
                doc_description VARCHAR(500),
                fiscal_year_end DATE,
                submission_date DATE,

                -- Status tracking
                records_imported INTEGER DEFAULT 0,
                status VARCHAR(50),
                error_message TEXT,

                -- File paths
                source_file_path TEXT,
                parsed_file_path TEXT,

                -- Change tracking (from edinet_master_history)
                change_type VARCHAR(50),
                old_values JSONB,
                new_values JSONB,

                -- Metadata
                created_by VARCHAR(100),
                script_name VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Create indexes
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_import_history_edinet ON import_history(edinet_code);",
            "CREATE INDEX IF NOT EXISTS idx_import_history_type ON import_history(import_type);",
            "CREATE INDEX IF NOT EXISTS idx_import_history_date ON import_history(import_date DESC);",
            "CREATE INDEX IF NOT EXISTS idx_import_history_status ON import_history(status);"
        ]

        for idx_sql in indexes:
            cursor.execute(idx_sql)

        print("✓ Created import_history table with indexes")

        # Step 4: Migrate data from edinet_master_history
        print("\n" + "=" * 60)
        print("STEP 4: Migrating data from edinet_master_history...")
        print("=" * 60)

        # Build dynamic migration based on actual columns
        migration_sql = """
            INSERT INTO import_history (
                edinet_code,
                securities_code,
                company_name,
                company_name_en,
                import_type,
                change_type,
                status,
                created_at,
                updated_at,
                created_by
            )
            SELECT
        """

        # Map columns that exist
        if 'edinet_code' in col_names:
            migration_sql += "edinet_code,"
        else:
            migration_sql += "NULL,"

        if 'securities_code' in col_names:
            migration_sql += "securities_code,"
        else:
            migration_sql += "NULL,"

        if 'company_name' in col_names:
            migration_sql += "company_name,"
        elif 'company_name_jp' in col_names:
            migration_sql += "company_name_jp,"
        else:
            migration_sql += "NULL,"

        if 'company_name_en' in col_names:
            migration_sql += "company_name_en,"
        else:
            migration_sql += "NULL,"

        migration_sql += "'master_update',"  # import_type

        if 'change_type' in col_names:
            migration_sql += "change_type,"
        elif 'action' in col_names:
            migration_sql += "action,"
        else:
            migration_sql += "'historical',"

        migration_sql += "'migrated',"  # status

        if 'created_at' in col_names:
            migration_sql += "created_at,"
        else:
            migration_sql += "CURRENT_TIMESTAMP,"

        if 'updated_at' in col_names:
            migration_sql += "updated_at,"
        else:
            migration_sql += "CURRENT_TIMESTAMP,"

        migration_sql += "'migration_from_edinet_master_history'"
        migration_sql += " FROM edinet_master_history;"

        cursor.execute(migration_sql)
        migrated_count = cursor.rowcount
        print(f"✓ Migrated {migrated_count} records")

        # Step 5: Create compatibility view
        print("\n" + "=" * 60)
        print("STEP 5: Creating compatibility view...")
        print("=" * 60)

        cursor.execute("DROP VIEW IF EXISTS edinet_master_history_view CASCADE;")
        cursor.execute("""
            CREATE VIEW edinet_master_history_view AS
            SELECT
                id,
                edinet_code,
                securities_code,
                company_name,
                company_name_en,
                change_type,
                old_values,
                new_values,
                created_at,
                updated_at,
                created_by
            FROM import_history
            WHERE import_type = 'master_update';
        """)

        print("✓ Created edinet_master_history_view for backward compatibility")

        # Step 6: Rename old table
        print("\n" + "=" * 60)
        print("STEP 6: Renaming old table...")
        print("=" * 60)

        old_table_name = f"edinet_master_history_old_{datetime.now().strftime('%Y%m%d')}"
        cursor.execute(f"ALTER TABLE edinet_master_history RENAME TO {old_table_name};")
        print(f"✓ Renamed edinet_master_history to {old_table_name}")

        # Step 7: Create view with original name
        cursor.execute("""
            CREATE VIEW edinet_master_history AS
            SELECT * FROM edinet_master_history_view;
        """)
        print("✓ Created edinet_master_history view (for full compatibility)")

        # Commit transaction
        conn.commit()

        # Final verification
        cursor.execute("SELECT COUNT(*) FROM import_history;")
        total = cursor.fetchone()[0]

        print("\n" + "=" * 80)
        print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print(f"• Created import_history table")
        print(f"• Migrated {migrated_count} records from edinet_master_history")
        print(f"• Total records in import_history: {total}")
        print(f"• Original table backed up as: {old_table_name}")
        print(f"• Backup file: {backup_file.name}")
        print(f"• Compatibility views created")
        print("\n✓ Refresh pgAdmin to see the new structure!")

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)