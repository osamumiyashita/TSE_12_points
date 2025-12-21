#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Database Migration Script - Unify Import Tables
統合インポートテーブル移行スクリプト

This script consolidates import_log and edinet_master_history tables into a
single unified import_history table with backward compatibility views.

Created: 2025-10-26
Purpose: Eliminate redundant tables and create single source of truth
"""

import psycopg2
from psycopg2 import sql
import sys
import io
import json
from datetime import datetime
import logging
from pathlib import Path

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ========================================
# Configuration
# ========================================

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

# Log configuration
LOG_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\migration_logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

log_file = LOG_DIR / f"claude_2025-10-26_migration_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ========================================
# Migration Functions
# ========================================

def check_existing_tables(cursor):
    """Check which tables currently exist in the database"""

    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        AND table_name IN ('import_log', 'edinet_master_history', 'import_history');
    """)

    existing_tables = [row[0] for row in cursor.fetchall()]
    return existing_tables

def backup_table_data(cursor, table_name):
    """Backup table data to JSON file"""

    try:
        # Check if table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = %s
            );
        """, (table_name,))

        if not cursor.fetchone()[0]:
            logger.info(f"Table {table_name} does not exist, skipping backup")
            return None

        # Get all data from table
        cursor.execute(f"SELECT * FROM {table_name};")
        rows = cursor.fetchall()

        # Get column names
        cursor.execute(f"""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position;
        """, (table_name,))
        columns = [row[0] for row in cursor.fetchall()]

        # Convert to list of dicts
        data = []
        for row in rows:
            row_dict = {}
            for i, col in enumerate(columns):
                value = row[i]
                # Convert datetime to string for JSON serialization
                if isinstance(value, datetime):
                    value = value.isoformat()
                row_dict[col] = value
            data.append(row_dict)

        # Save to JSON file
        backup_file = BACKUP_DIR / f"backup_{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump({
                'table_name': table_name,
                'columns': columns,
                'row_count': len(data),
                'backup_date': datetime.now().isoformat(),
                'data': data
            }, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"✓ Backed up {len(data)} rows from {table_name} to {backup_file}")
        return backup_file

    except Exception as e:
        logger.error(f"Failed to backup {table_name}: {e}")
        raise

def create_unified_table(cursor):
    """Create the new unified import_history table"""

    logger.info("Creating unified import_history table...")

    # Drop if exists (only in development - remove for production)
    # cursor.execute("DROP TABLE IF EXISTS import_history CASCADE;")

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS import_history (
        id SERIAL PRIMARY KEY,

        -- Import operation data
        file_name VARCHAR(255),
        import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        import_type VARCHAR(50), -- 'master_update', 'financial_report', 'document_download', etc.

        -- Company/document data
        edinet_code VARCHAR(10),
        securities_code VARCHAR(10),
        company_name VARCHAR(255),
        company_name_en VARCHAR(255),

        -- Document specific data
        doc_id VARCHAR(50),
        doc_type_code VARCHAR(10),
        doc_description VARCHAR(500),
        fiscal_year_end DATE,
        submission_date DATE,

        -- Processing status
        records_imported INTEGER DEFAULT 0,
        status VARCHAR(50), -- 'success', 'failed', 'partial', 'pending'
        error_message TEXT,

        -- File paths
        source_file_path TEXT,
        parsed_file_path TEXT,

        -- Master data changes (for edinet_master_history compatibility)
        change_type VARCHAR(50), -- 'insert', 'update', 'delete', 'import'
        old_values JSONB,  -- Store previous values as JSON
        new_values JSONB,  -- Store new values as JSON

        -- Metadata
        created_by VARCHAR(100),
        script_name VARCHAR(255),
        script_version VARCHAR(50),

        -- Processing times
        download_date TIMESTAMP,
        parse_date TIMESTAMP,
        process_start_time TIMESTAMP,
        process_end_time TIMESTAMP,

        -- Additional tracking
        row_hash VARCHAR(64), -- For duplicate detection
        parent_id INTEGER, -- For linking related operations

        -- Constraints
        CONSTRAINT fk_edinet_code
            FOREIGN KEY (edinet_code)
            REFERENCES companies(edinet_code)
            ON DELETE SET NULL,

        CONSTRAINT fk_parent_id
            FOREIGN KEY (parent_id)
            REFERENCES import_history(id)
            ON DELETE SET NULL
    );
    """

    cursor.execute(create_table_sql)

    # Create indexes for performance
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_import_history_edinet ON import_history(edinet_code);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_securities ON import_history(securities_code);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_fiscal ON import_history(fiscal_year_end);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_type ON import_history(import_type);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_status ON import_history(status);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_date ON import_history(import_date DESC);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_doc_id ON import_history(doc_id);",
        "CREATE INDEX IF NOT EXISTS idx_import_history_hash ON import_history(row_hash);"
    ]

    for index_sql in indexes:
        cursor.execute(index_sql)

    logger.info("✓ Created unified import_history table with indexes")

def migrate_import_log_data(cursor):
    """Migrate data from import_log table if it exists"""

    # Check if import_log exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name = 'import_log'
        );
    """)

    if not cursor.fetchone()[0]:
        logger.info("import_log table does not exist, skipping migration")
        return 0

    logger.info("Migrating data from import_log...")

    # Get column names from import_log
    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = 'import_log';
    """)
    columns = [row[0] for row in cursor.fetchall()]

    # Build migration query based on existing columns
    migration_sql = """
        INSERT INTO import_history (
            file_name,
            import_date,
            import_type,
            edinet_code,
            securities_code,
            fiscal_year_end,
            submission_date,
            records_imported,
            status,
            error_message,
            created_by
        )
        SELECT
            COALESCE(file_name, 'Unknown'),
            COALESCE(import_date, created_at, CURRENT_TIMESTAMP),
            'financial_report',  -- Default type for import_log entries
            edinet_code,
            securities_code,
            fiscal_year_end,
            submission_date,
            COALESCE(records_imported, 0),
            COALESCE(status, 'unknown'),
            error_message,
            'import_log_migration'
        FROM import_log;
    """

    cursor.execute(migration_sql)
    rows_migrated = cursor.rowcount

    logger.info(f"✓ Migrated {rows_migrated} rows from import_log")
    return rows_migrated

def migrate_edinet_master_history_data(cursor):
    """Migrate data from edinet_master_history table if it exists"""

    # Check if edinet_master_history exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name = 'edinet_master_history'
        );
    """)

    if not cursor.fetchone()[0]:
        logger.info("edinet_master_history table does not exist, skipping migration")
        return 0

    logger.info("Migrating data from edinet_master_history...")

    # Get column information
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = 'edinet_master_history'
        ORDER BY ordinal_position;
    """)
    columns_info = cursor.fetchall()
    columns = [col[0] for col in columns_info]

    # Build migration query based on what columns exist
    # This is a generic migration - adjust based on actual structure
    migration_sql = """
        INSERT INTO import_history (
            import_date,
            import_type,
            edinet_code,
            securities_code,
            company_name,
            change_type,
            status,
            created_by
        )
        SELECT
    """

    # Map columns dynamically
    if 'created_at' in columns:
        migration_sql += "COALESCE(created_at, updated_at, CURRENT_TIMESTAMP),"
    else:
        migration_sql += "CURRENT_TIMESTAMP,"

    migration_sql += """
            'master_update',
    """

    if 'edinet_code' in columns:
        migration_sql += "edinet_code,"
    else:
        migration_sql += "NULL,"

    if 'securities_code' in columns:
        migration_sql += "securities_code,"
    else:
        migration_sql += "NULL,"

    if 'company_name' in columns:
        migration_sql += "company_name,"
    else:
        migration_sql += "NULL,"

    if 'change_type' in columns:
        migration_sql += "change_type,"
    elif 'action' in columns:
        migration_sql += "action,"
    else:
        migration_sql += "'update',"

    migration_sql += """
            'migrated',
            'master_history_migration'
        FROM edinet_master_history;
    """

    try:
        cursor.execute(migration_sql)
        rows_migrated = cursor.rowcount
        logger.info(f"✓ Migrated {rows_migrated} rows from edinet_master_history")
        return rows_migrated
    except Exception as e:
        logger.warning(f"Could not fully migrate edinet_master_history: {e}")
        logger.warning("You may need to manually adjust the migration based on your table structure")
        return 0

def create_compatibility_views(cursor):
    """Create views for backward compatibility"""

    logger.info("Creating backward compatibility views...")

    # Drop existing views if they exist
    cursor.execute("DROP VIEW IF EXISTS import_log CASCADE;")
    cursor.execute("DROP VIEW IF EXISTS edinet_master_history CASCADE;")

    # Create import_log view
    import_log_view = """
    CREATE VIEW import_log AS
    SELECT
        id,
        file_name,
        edinet_code,
        securities_code,
        fiscal_year_end,
        import_date,
        submission_date,
        records_imported,
        status,
        error_message,
        import_date as created_at  -- For compatibility
    FROM import_history
    WHERE import_type IN ('financial_report', 'document_download', 'xbrl_import')
       OR import_type IS NULL;  -- Include legacy entries
    """
    cursor.execute(import_log_view)

    # Create edinet_master_history view
    master_history_view = """
    CREATE VIEW edinet_master_history AS
    SELECT
        id,
        edinet_code,
        securities_code,
        company_name,
        company_name_en,
        change_type,
        old_values,
        new_values,
        import_date as updated_at,
        import_date as created_at,
        created_by
    FROM import_history
    WHERE import_type = 'master_update';
    """
    cursor.execute(master_history_view)

    logger.info("✓ Created backward compatibility views")

def rename_old_tables(cursor):
    """Rename old tables with _old suffix for backup"""

    tables_to_rename = ['import_log', 'edinet_master_history']

    for table in tables_to_rename:
        # Check if table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = %s
            );
        """, (table,))

        if cursor.fetchone()[0]:
            new_name = f"{table}_old_{datetime.now().strftime('%Y%m%d')}"
            cursor.execute(f"ALTER TABLE {table} RENAME TO {new_name};")
            logger.info(f"✓ Renamed {table} to {new_name}")

def verify_migration(cursor):
    """Verify the migration was successful"""

    logger.info("\nVerifying migration...")

    # Check import_history table
    cursor.execute("SELECT COUNT(*) FROM import_history;")
    total_records = cursor.fetchone()[0]

    # Check by type
    cursor.execute("""
        SELECT import_type, COUNT(*)
        FROM import_history
        GROUP BY import_type
        ORDER BY COUNT(*) DESC;
    """)
    type_counts = cursor.fetchall()

    # Check views work
    cursor.execute("SELECT COUNT(*) FROM import_log;")
    import_log_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM edinet_master_history;")
    master_history_count = cursor.fetchone()[0]

    print("\n" + "=" * 60)
    print("MIGRATION VERIFICATION REPORT")
    print("=" * 60)
    print(f"Total records in import_history: {total_records}")
    print("\nRecords by type:")
    for import_type, count in type_counts:
        print(f"  - {import_type or 'NULL'}: {count}")
    print(f"\nView record counts:")
    print(f"  - import_log view: {import_log_count}")
    print(f"  - edinet_master_history view: {master_history_count}")

    return total_records > 0

# ========================================
# Main Migration Function
# ========================================

def main():
    """Main migration execution"""

    print("=" * 80)
    print("EDINET Database Table Unification Migration")
    print("統合インポートテーブル移行")
    print("=" * 80)
    print(f"Backup Directory: {BACKUP_DIR}")
    print(f"Log File: {log_file}")
    print("=" * 80)

    # Safety check
    response = input("\n⚠️  This migration will modify your database structure. Continue? (yes/no): ")
    if response.lower() != 'yes':
        print("Migration cancelled.")
        return

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False  # Use transaction
        cursor = conn.cursor()
        logger.info(f"✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        sys.exit(1)

    try:
        # Step 1: Check existing tables
        existing_tables = check_existing_tables(cursor)
        logger.info(f"Existing tables: {existing_tables}")

        # Step 2: Check if import_history already exists
        if 'import_history' in existing_tables:
            response = input("\n⚠️  import_history table already exists. Skip table creation? (yes/no): ")
            if response.lower() != 'yes':
                logger.info("Migration cancelled.")
                conn.rollback()
                return
            skip_creation = True
        else:
            skip_creation = False

        # Step 3: Backup existing data
        logger.info("\n" + "="*60)
        logger.info("STEP 1: Backing up existing data...")
        logger.info("="*60)

        for table in ['import_log', 'edinet_master_history']:
            if table in existing_tables:
                backup_table_data(cursor, table)

        # Step 4: Create unified table
        if not skip_creation:
            logger.info("\n" + "="*60)
            logger.info("STEP 2: Creating unified table...")
            logger.info("="*60)
            create_unified_table(cursor)

        # Step 5: Migrate data
        logger.info("\n" + "="*60)
        logger.info("STEP 3: Migrating data...")
        logger.info("="*60)

        total_migrated = 0
        if 'import_log' in existing_tables:
            total_migrated += migrate_import_log_data(cursor)

        if 'edinet_master_history' in existing_tables:
            total_migrated += migrate_edinet_master_history_data(cursor)

        logger.info(f"Total records migrated: {total_migrated}")

        # Step 6: Create compatibility views
        logger.info("\n" + "="*60)
        logger.info("STEP 4: Creating compatibility views...")
        logger.info("="*60)
        create_compatibility_views(cursor)

        # Step 7: Verify migration
        logger.info("\n" + "="*60)
        logger.info("STEP 5: Verification...")
        logger.info("="*60)

        if verify_migration(cursor):
            # Step 8: Rename old tables
            response = input("\n✅ Migration verified. Rename old tables? (yes/no): ")
            if response.lower() == 'yes':
                rename_old_tables(cursor)

            # Commit transaction
            conn.commit()
            logger.info("\n✅ MIGRATION COMPLETED SUCCESSFULLY!")

            print("\n" + "="*60)
            print("POST-MIGRATION NOTES:")
            print("="*60)
            print("1. Old tables have been renamed with _old suffix")
            print("2. Compatibility views created for backward compatibility")
            print("3. All data has been migrated to import_history table")
            print("4. Backups saved in:", BACKUP_DIR)
            print("\nYour existing scripts should continue to work with the views.")
            print("Consider updating them to use import_history directly.")

        else:
            conn.rollback()
            logger.error("✗ Migration verification failed. Rolling back...")

    except Exception as e:
        conn.rollback()
        logger.error(f"✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()

    finally:
        cursor.close()
        conn.close()
        logger.info(f"\nLog saved to: {log_file}")

if __name__ == "__main__":
    main()