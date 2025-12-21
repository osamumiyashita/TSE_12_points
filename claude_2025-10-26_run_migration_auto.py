#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Database Migration Script - Automated Runner
This script runs the migration automatically without user prompts
Created: 2025-10-26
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

# Import the migration functions
sys.path.append(str(Path(__file__).parent))
from claude_2025_10_26_unify_import_tables_migration import (
    DB_CONFIG, BACKUP_DIR, LOG_DIR,
    check_existing_tables, backup_table_data, create_unified_table,
    migrate_import_log_data, migrate_edinet_master_history_data,
    create_compatibility_views, verify_migration, rename_old_tables
)

# Setup logging
log_file = LOG_DIR / f"claude_2025-10-26_auto_migration_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def run_automated_migration():
    """Run migration without user prompts"""

    print("=" * 80)
    print("EDINET Database Table Unification Migration - AUTOMATED")
    print("統合インポートテーブル移行 - 自動実行")
    print("=" * 80)
    print(f"Backup Directory: {BACKUP_DIR}")
    print(f"Log File: {log_file}")
    print("=" * 80)

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False  # Use transaction
        cursor = conn.cursor()
        logger.info(f"✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        logger.error("Make sure PostgreSQL is running and accessible")
        sys.exit(1)

    try:
        # Step 1: Check existing tables
        logger.info("\n" + "="*60)
        logger.info("CHECKING EXISTING TABLES...")
        logger.info("="*60)

        existing_tables = check_existing_tables(cursor)
        logger.info(f"Found existing tables: {existing_tables}")

        # Step 2: Check if import_history already exists
        skip_creation = False
        if 'import_history' in existing_tables:
            logger.info("⚠️  import_history table already exists. Will skip creation and just migrate data.")
            skip_creation = True

        # Step 3: Backup existing data
        logger.info("\n" + "="*60)
        logger.info("STEP 1: BACKING UP EXISTING DATA...")
        logger.info("="*60)

        backup_files = []
        for table in ['import_log', 'edinet_master_history']:
            if table in existing_tables:
                backup_file = backup_table_data(cursor, table)
                if backup_file:
                    backup_files.append(backup_file)

        logger.info(f"Created {len(backup_files)} backup files")

        # Step 4: Create unified table
        if not skip_creation:
            logger.info("\n" + "="*60)
            logger.info("STEP 2: CREATING UNIFIED TABLE...")
            logger.info("="*60)
            create_unified_table(cursor)
        else:
            logger.info("\n" + "="*60)
            logger.info("STEP 2: SKIPPING TABLE CREATION (already exists)...")
            logger.info("="*60)

        # Step 5: Migrate data
        logger.info("\n" + "="*60)
        logger.info("STEP 3: MIGRATING DATA...")
        logger.info("="*60)

        total_migrated = 0

        if 'import_log' in existing_tables:
            try:
                count = migrate_import_log_data(cursor)
                total_migrated += count
                logger.info(f"Migrated {count} records from import_log")
            except Exception as e:
                logger.warning(f"Could not migrate import_log: {e}")

        if 'edinet_master_history' in existing_tables:
            try:
                count = migrate_edinet_master_history_data(cursor)
                total_migrated += count
                logger.info(f"Migrated {count} records from edinet_master_history")
            except Exception as e:
                logger.warning(f"Could not migrate edinet_master_history: {e}")

        logger.info(f"Total records migrated: {total_migrated}")

        # Step 6: Create compatibility views
        logger.info("\n" + "="*60)
        logger.info("STEP 4: CREATING COMPATIBILITY VIEWS...")
        logger.info("="*60)

        create_compatibility_views(cursor)

        # Step 7: Verify migration
        logger.info("\n" + "="*60)
        logger.info("STEP 5: VERIFYING MIGRATION...")
        logger.info("="*60)

        if verify_migration(cursor):
            # Step 8: Rename old tables (automatically)
            logger.info("\n" + "="*60)
            logger.info("STEP 6: RENAMING OLD TABLES...")
            logger.info("="*60)

            rename_old_tables(cursor)

            # Commit transaction
            conn.commit()
            logger.info("\n✅ MIGRATION COMPLETED SUCCESSFULLY!")

            # Final verification
            cursor.execute("SELECT COUNT(*) FROM import_history;")
            total_records = cursor.fetchone()[0]

            print("\n" + "="*80)
            print("✅ MIGRATION SUCCESSFUL!")
            print("="*80)
            print(f"• Total records in import_history: {total_records}")
            print(f"• Backup files created: {len(backup_files)}")
            print(f"• Old tables renamed with _old suffix")
            print(f"• Compatibility views created")
            print("\nYou can now refresh pgAdmin to see:")
            print("  - import_history (new unified table)")
            print("  - import_log (view)")
            print("  - edinet_master_history (view)")
            print("\nYour existing scripts will continue to work!")

            return True
        else:
            conn.rollback()
            logger.error("✗ Migration verification failed. Rolling back...")
            return False

    except Exception as e:
        conn.rollback()
        logger.error(f"✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        cursor.close()
        conn.close()
        logger.info(f"\nLog saved to: {log_file}")
        print(f"\nDetailed log: {log_file}")

if __name__ == "__main__":
    success = run_automated_migration()
    sys.exit(0 if success else 1)