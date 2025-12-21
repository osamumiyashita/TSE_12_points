#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bulk CSV Import with Deduplication
全CSVファイルの一括インポート（重複チェック付き）

This script:
1. Scans all directories in edinet_downloads/unzip
2. Finds the largest CSV (yuho-data) in each directory
3. Checks if data already exists in database
4. Imports only new data to avoid duplication
5. Tracks all imports in import_history table

Created: 2025-10-26
"""

import os
import sys
import io
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from pathlib import Path
from datetime import datetime
import re
import hashlib
import logging

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bulk_import.log', encoding='utf-8')
    ]
)

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Directories
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

# Column mapping from Japanese CSV to database
COLUMN_MAPPING = {
    '要素ID': 'element_id',
    '項目名': 'element_name_jp',
    'コンテキストID': 'context_ref',
    '相対年度': 'period_label_jp',
    '連結・個別': 'consolidation_type',
    '期間・時点': 'period_type',
    'ユニットID': 'unit_ref',
    '単位': 'unit_type',
    '値': 'value'
}

class EDINETBulkImporter:
    def __init__(self):
        """Initialize importer with database connection"""
        self.conn = None
        self.cursor = None
        self.processed_dirs = set()
        self.import_stats = {
            'total_dirs': 0,
            'processed': 0,
            'skipped': 0,
            'errors': 0,
            'rows_imported': 0,
            'rows_skipped': 0
        }

    def connect_db(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            logging.info("✓ Connected to database")
            return True
        except Exception as e:
            logging.error(f"❌ Database connection failed: {e}")
            return False

    def check_already_imported(self, edinet_code, fiscal_year_end):
        """Check if data already exists for this company and fiscal year"""
        try:
            # Check in import_history table
            self.cursor.execute("""
                SELECT COUNT(*)
                FROM import_history
                WHERE edinet_code = %s
                AND fiscal_year_end = %s
                AND status = 'success'
            """, (edinet_code, fiscal_year_end))

            import_count = self.cursor.fetchone()[0]

            # Also check actual data in financial_reports
            self.cursor.execute("""
                SELECT COUNT(*)
                FROM financial_reports
                WHERE edinet_code = %s
                AND fiscal_year_end = %s
            """, (edinet_code, fiscal_year_end))

            data_count = self.cursor.fetchone()[0]

            if import_count > 0 or data_count > 100:  # If already imported or has substantial data
                logging.info(f"  ⏭️  Already imported: {edinet_code} for {fiscal_year_end} ({data_count} records)")
                return True

            return False

        except Exception as e:
            logging.warning(f"  ⚠️  Error checking import status: {e}")
            return False

    def extract_info_from_dirname(self, dirname: str) -> dict:
        """Extract company info from directory name"""
        # Pattern: {securities_code}_{edinet_code}_yuho_{year}-{month}
        pattern = r"(\d+)_([A-Z]\d+)_yuho_(\d{4})-(\d{2})"
        match = re.match(pattern, dirname)

        if match:
            return {
                "securities_code": match.group(1),
                "edinet_code": match.group(2),
                "fiscal_year": int(match.group(3)),
                "fiscal_month": int(match.group(4)),
                "fiscal_year_end": f"{match.group(3)}-{match.group(4):0>2}-01"
            }
        return {}

    def find_largest_csv(self, directory: Path):
        """Find the largest CSV file in directory (usually the main data file)"""
        csv_files = list(directory.glob("**/*.csv"))

        if not csv_files:
            return None

        # Sort by file size and return largest
        largest_csv = max(csv_files, key=lambda f: f.stat().st_size)

        # Log file info
        size_mb = largest_csv.stat().st_size / (1024 * 1024)
        logging.info(f"  📄 Found CSV: {largest_csv.name} ({size_mb:.2f} MB)")

        return largest_csv

    def process_directory(self, dir_path: Path):
        """Process a single unzipped directory"""

        dir_name = dir_path.name
        logging.info(f"\n📁 Processing: {dir_name}")

        # Extract company info
        info = self.extract_info_from_dirname(dir_name)

        if not info:
            logging.warning(f"  ⚠️  Cannot parse directory name: {dir_name}")
            self.import_stats['errors'] += 1
            return False

        edinet_code = info['edinet_code']
        fiscal_year_end = info['fiscal_year_end']

        # Check if already imported
        if self.check_already_imported(edinet_code, fiscal_year_end):
            self.import_stats['skipped'] += 1
            return False

        # Find largest CSV
        csv_path = self.find_largest_csv(dir_path)

        if not csv_path:
            logging.warning(f"  ⚠️  No CSV files found in {dir_name}")
            self.import_stats['errors'] += 1
            return False

        # Import CSV data
        return self.import_csv_data(csv_path, info)

    def import_csv_data(self, csv_path: Path, info: dict):
        """Import CSV data to database with deduplication"""

        try:
            # Read CSV with proper encoding
            logging.info(f"  📖 Reading CSV...")
            df = pd.read_csv(csv_path, encoding='utf-16', sep='\t', low_memory=False)
            logging.info(f"  📊 Loaded {len(df)} rows")

            # Prepare data
            df_import = pd.DataFrame()

            # Map columns
            for csv_col, db_col in COLUMN_MAPPING.items():
                if csv_col in df.columns:
                    df_import[db_col] = df[csv_col]

            # Add company info
            df_import['edinet_code'] = info['edinet_code']
            df_import['securities_code'] = info['securities_code']
            df_import['fiscal_year_end'] = info['fiscal_year_end']
            df_import['submission_date'] = datetime.now().date()

            # Clean data
            df_import = df_import.where(pd.notnull(df_import), None)

            # Ensure company exists in edinet_master
            self.cursor.execute("""
                INSERT INTO edinet_master (edinet_code, securities_code)
                VALUES (%s, %s)
                ON CONFLICT (edinet_code) DO
                UPDATE SET securities_code = COALESCE(edinet_master.securities_code, EXCLUDED.securities_code)
            """, (info['edinet_code'], info['securities_code']))

            # Batch insert with ON CONFLICT to handle duplicates
            logging.info(f"  💾 Importing to database...")

            # Prepare values for batch insert
            values = []
            for _, row in df_import.iterrows():
                values.append((
                    row.get('edinet_code'),
                    row.get('securities_code'),
                    row.get('fiscal_year_end'),
                    row.get('submission_date'),
                    row.get('element_id'),
                    row.get('element_name_jp'),
                    row.get('context_ref'),
                    row.get('period_label_jp'),
                    row.get('consolidation_type'),
                    row.get('period_type'),
                    row.get('unit_ref'),
                    row.get('unit_type'),
                    str(row.get('value')) if row.get('value') is not None else None
                ))

            # Batch insert with conflict handling
            insert_query = """
                INSERT INTO financial_reports (
                    edinet_code, securities_code, fiscal_year_end, submission_date,
                    element_id, element_name_jp, context_ref, period_label_jp,
                    consolidation_type, period_type, unit_ref, unit_type, value
                ) VALUES %s
                ON CONFLICT (edinet_code, element_id, context_ref, fiscal_year_end)
                DO NOTHING
            """

            execute_values(self.cursor, insert_query, values, page_size=1000)

            # Get actual insert count
            inserted_count = self.cursor.rowcount

            # Record import in history
            self.cursor.execute("""
                INSERT INTO import_history (
                    edinet_code, securities_code, fiscal_year_end,
                    import_date, source_file, records_imported, status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                info['edinet_code'],
                info['securities_code'],
                info['fiscal_year_end'],
                datetime.now(),
                csv_path.name,
                inserted_count,
                'success'
            ))

            self.conn.commit()

            logging.info(f"  ✅ Imported {inserted_count} new records (skipped {len(values) - inserted_count} duplicates)")

            self.import_stats['rows_imported'] += inserted_count
            self.import_stats['rows_skipped'] += (len(values) - inserted_count)
            self.import_stats['processed'] += 1

            return True

        except Exception as e:
            self.conn.rollback()
            logging.error(f"  ❌ Import failed: {e}")

            # Record failure in history
            try:
                self.cursor.execute("""
                    INSERT INTO import_history (
                        edinet_code, securities_code, fiscal_year_end,
                        import_date, source_file, status, error_message
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    info.get('edinet_code'),
                    info.get('securities_code'),
                    info.get('fiscal_year_end'),
                    datetime.now(),
                    csv_path.name if csv_path else 'unknown',
                    'failed',
                    str(e)[:500]
                ))
                self.conn.commit()
            except:
                pass

            self.import_stats['errors'] += 1
            return False

    def run_bulk_import(self):
        """Run bulk import for all directories"""

        print("=" * 80)
        print("EDINET BULK CSV IMPORT WITH DEDUPLICATION")
        print("=" * 80)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Source: {UNZIP_DIR}")
        print()

        # Connect to database
        if not self.connect_db():
            return

        # Get all directories
        directories = [d for d in UNZIP_DIR.iterdir() if d.is_dir()]
        self.import_stats['total_dirs'] = len(directories)

        logging.info(f"Found {len(directories)} directories to process")

        # Process each directory
        for idx, dir_path in enumerate(directories, 1):
            logging.info(f"\n[{idx}/{len(directories)}] " + "="*60)
            self.process_directory(dir_path)

            # Progress report every 10 directories
            if idx % 10 == 0:
                self.print_progress()

        # Final summary
        self.print_final_summary()

        # Close database connection
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def print_progress(self):
        """Print progress statistics"""
        print("\n" + "-"*60)
        print("PROGRESS UPDATE")
        print(f"  Processed: {self.import_stats['processed']}")
        print(f"  Skipped: {self.import_stats['skipped']}")
        print(f"  Errors: {self.import_stats['errors']}")
        print(f"  Rows imported: {self.import_stats['rows_imported']:,}")
        print(f"  Rows skipped: {self.import_stats['rows_skipped']:,}")
        print("-"*60 + "\n")

    def print_final_summary(self):
        """Print final import summary"""
        print("\n" + "="*80)
        print("IMPORT SUMMARY")
        print("="*80)
        print(f"Total directories: {self.import_stats['total_dirs']}")
        print(f"Successfully processed: {self.import_stats['processed']}")
        print(f"Skipped (already imported): {self.import_stats['skipped']}")
        print(f"Failed: {self.import_stats['errors']}")
        print(f"Total rows imported: {self.import_stats['rows_imported']:,}")
        print(f"Total rows skipped (duplicates): {self.import_stats['rows_skipped']:,}")
        print()
        print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)

def main():
    """Main execution"""
    importer = EDINETBulkImporter()

    try:
        importer.run_bulk_import()
    except KeyboardInterrupt:
        print("\n\n⚠️  Import interrupted by user")
        importer.print_final_summary()
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()