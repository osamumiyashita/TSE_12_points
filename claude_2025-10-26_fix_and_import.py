#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix Database Trigger and Import CSV Data
データベーストリガーの修正とCSVデータのインポート

This script:
1. Fixes the problematic trigger
2. Imports CSV data from unzip directories
3. Uses the correct existing table structure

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
import logging

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('fix_and_import.log', encoding='utf-8')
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
    '項目名': 'element_label',
    'コンテキストID': 'context_id',
    '相対年度': 'period_label',
    '連結・個別': 'consolidation_type',
    '期間・時点': 'period_type',
    'ユニットID': 'unit_ref',
    '単位': 'unit_label',
    '値': 'value_text'
}

class EDINETImporter:
    def __init__(self):
        """Initialize importer"""
        self.conn = None
        self.cursor = None
        self.import_stats = {
            'total_dirs': 0,
            'processed': 0,
            'skipped': 0,
            'errors': 0,
            'rows_imported': 0
        }

    def connect_db(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            logging.info("✅ Connected to database")
            return True
        except Exception as e:
            logging.error(f"❌ Database connection failed: {e}")
            return False

    def fix_trigger(self):
        """Fix the problematic trigger"""
        logging.info("🔧 Fixing database trigger...")

        try:
            # First, drop the problematic trigger
            self.cursor.execute("""
                DROP TRIGGER IF EXISTS edinet_master_history_trigger ON edinet_master;
            """)

            # Drop the function if exists
            self.cursor.execute("""
                DROP FUNCTION IF EXISTS track_edinet_master_changes() CASCADE;
            """)

            # Create the missing table if needed OR create a new simpler trigger
            # Let's create a simpler history table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS edinet_master_history (
                    id SERIAL PRIMARY KEY,
                    edinet_code VARCHAR(10),
                    operation VARCHAR(10),
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    old_data JSONB,
                    new_data JSONB
                );
            """)

            # Create a simpler trigger function
            self.cursor.execute("""
                CREATE OR REPLACE FUNCTION track_edinet_master_changes()
                RETURNS TRIGGER AS $$
                BEGIN
                    IF TG_OP = 'INSERT' THEN
                        INSERT INTO edinet_master_history(edinet_code, operation, new_data)
                        VALUES (NEW.edinet_code, 'INSERT', to_jsonb(NEW));
                    ELSIF TG_OP = 'UPDATE' THEN
                        INSERT INTO edinet_master_history(edinet_code, operation, old_data, new_data)
                        VALUES (NEW.edinet_code, 'UPDATE', to_jsonb(OLD), to_jsonb(NEW));
                    ELSIF TG_OP = 'DELETE' THEN
                        INSERT INTO edinet_master_history(edinet_code, operation, old_data)
                        VALUES (OLD.edinet_code, 'DELETE', to_jsonb(OLD));
                    END IF;
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
            """)

            # Recreate the trigger
            self.cursor.execute("""
                CREATE TRIGGER edinet_master_history_trigger
                AFTER INSERT OR UPDATE OR DELETE ON edinet_master
                FOR EACH ROW EXECUTE FUNCTION track_edinet_master_changes();
            """)

            self.conn.commit()
            logging.info("✅ Trigger fixed successfully")
            return True

        except Exception as e:
            self.conn.rollback()
            logging.error(f"❌ Failed to fix trigger: {e}")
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

    def check_already_imported(self, company_code, source_file):
        """Check if data already exists"""
        try:
            # Check in edinet.financial_data
            self.cursor.execute("""
                SELECT COUNT(*)
                FROM edinet.financial_data
                WHERE company_code = %s AND source_file = %s
            """, (company_code, source_file))

            count = self.cursor.fetchone()[0]
            return count > 0

        except Exception as e:
            logging.warning(f"Error checking import status: {e}")
            return False

    def find_largest_csv(self, directory: Path):
        """Find the largest CSV file in directory"""
        csv_files = list(directory.glob("**/*.csv"))

        if not csv_files:
            return None

        # Sort by file size and return largest
        largest_csv = max(csv_files, key=lambda f: f.stat().st_size)
        size_mb = largest_csv.stat().st_size / (1024 * 1024)
        logging.info(f"  📄 Found CSV: {largest_csv.name} ({size_mb:.2f} MB)")

        return largest_csv

    def import_to_edinet_schema(self, csv_path: Path, info: dict):
        """Import CSV data to edinet.financial_data table"""

        try:
            # Read CSV with proper encoding
            logging.info(f"  📖 Reading CSV...")
            df = pd.read_csv(csv_path, encoding='utf-16', sep='\t', low_memory=False)
            logging.info(f"  📊 Loaded {len(df)} rows")

            # Prepare data for edinet.financial_data
            values = []

            for _, row in df.iterrows():
                # Extract numeric value if possible
                value_str = str(row.get('値', ''))
                value_numeric = None
                value_decimal = None

                try:
                    # Try to convert to numeric
                    if value_str and value_str != 'nan':
                        # Remove commas and try conversion
                        clean_value = value_str.replace(',', '').replace('、', '')
                        if '.' in clean_value:
                            value_decimal = float(clean_value)
                        else:
                            value_numeric = int(clean_value)
                except:
                    pass  # Keep as text only

                # Determine fiscal year from period label
                period_label = row.get('相対年度', '')
                fiscal_year = info['fiscal_year']
                if '前期' in str(period_label):
                    fiscal_year -= 1
                elif '前々期' in str(period_label):
                    fiscal_year -= 2

                values.append((
                    info['edinet_code'],  # company_code
                    None,  # company_name (will be updated from edinet_master)
                    csv_path.name,  # source_file
                    row.get('要素ID', ''),  # element_id
                    row.get('項目名', ''),  # element_label
                    row.get('コンテキストID', ''),  # context_id
                    row.get('相対年度', ''),  # context_label (using period label)
                    row.get('期間・時点', ''),  # period_type
                    row.get('相対年度', ''),  # period_label
                    row.get('単位', ''),  # unit_type
                    row.get('単位', ''),  # unit_label
                    value_str if value_str != 'nan' else None,  # value_text
                    value_numeric,  # value_numeric
                    value_decimal,  # value_decimal
                    fiscal_year,  # fiscal_year
                    None,  # period_start_date
                    info['fiscal_year_end'],  # period_end_date
                    datetime.now().date(),  # filing_date
                    None,  # data_category
                    None   # data_subcategory
                ))

            # Batch insert into edinet.financial_data
            insert_query = """
                INSERT INTO edinet.financial_data (
                    company_code, company_name, source_file, element_id, element_label,
                    context_id, context_label, period_type, period_label,
                    unit_type, unit_label, value_text, value_numeric, value_decimal,
                    fiscal_year, period_start_date, period_end_date, filing_date,
                    data_category, data_subcategory
                ) VALUES %s
                ON CONFLICT DO NOTHING
            """

            execute_values(self.cursor, insert_query, values, page_size=1000)
            inserted_count = self.cursor.rowcount

            # Update company name from edinet_master
            self.cursor.execute("""
                UPDATE edinet.financial_data fd
                SET company_name = em.company_name_jp
                FROM edinet_master em
                WHERE fd.company_code = em.edinet_code
                AND fd.company_name IS NULL;
            """)

            # Also ensure company exists in edinet.companies
            self.cursor.execute("""
                INSERT INTO edinet.companies (company_code, company_name)
                SELECT DISTINCT edinet_code, company_name_jp
                FROM edinet_master
                WHERE edinet_code = %s
                ON CONFLICT (company_code) DO NOTHING;
            """, (info['edinet_code'],))

            # Record in edinet.import_log
            self.cursor.execute("""
                INSERT INTO edinet.import_log (
                    company_code, company_name,
                    source_file, import_date, records_imported, status
                ) VALUES (
                    %s,
                    (SELECT company_name_jp FROM edinet_master WHERE edinet_code = %s LIMIT 1),
                    %s, %s, %s, %s
                )
            """, (
                info['edinet_code'],
                info['edinet_code'],
                csv_path.name,
                datetime.now(),
                inserted_count,
                'success'
            ))

            self.conn.commit()

            logging.info(f"  ✅ Imported {inserted_count} records to edinet.financial_data")
            self.import_stats['rows_imported'] += inserted_count
            self.import_stats['processed'] += 1

            return True

        except Exception as e:
            self.conn.rollback()
            logging.error(f"  ❌ Import failed: {e}")
            self.import_stats['errors'] += 1
            return False

    def process_directory(self, dir_path: Path):
        """Process a single directory"""

        dir_name = dir_path.name
        logging.info(f"\n📁 Processing: {dir_name}")

        # Extract company info
        info = self.extract_info_from_dirname(dir_name)

        if not info:
            logging.warning(f"  ⚠️  Cannot parse directory name: {dir_name}")
            self.import_stats['errors'] += 1
            return False

        # Find largest CSV
        csv_path = self.find_largest_csv(dir_path)

        if not csv_path:
            logging.warning(f"  ⚠️  No CSV files found")
            self.import_stats['errors'] += 1
            return False

        # Check if already imported
        if self.check_already_imported(info['edinet_code'], csv_path.name):
            logging.info(f"  ⏭️  Already imported")
            self.import_stats['skipped'] += 1
            return False

        # Import to edinet schema
        return self.import_to_edinet_schema(csv_path, info)

    def run_import(self):
        """Run the import process"""

        print("="*80)
        print("FIX DATABASE AND IMPORT CSV DATA")
        print("="*80)

        # Connect to database
        if not self.connect_db():
            return

        # Fix the trigger
        if not self.fix_trigger():
            logging.error("Failed to fix trigger, but continuing...")

        # Get all directories
        directories = [d for d in UNZIP_DIR.iterdir() if d.is_dir()]
        self.import_stats['total_dirs'] = len(directories)

        logging.info(f"\nFound {len(directories)} directories to process")

        # Process each directory
        for idx, dir_path in enumerate(directories, 1):
            logging.info(f"\n[{idx}/{len(directories)}] " + "="*50)
            self.process_directory(dir_path)

            # Progress report
            if idx % 10 == 0:
                print(f"\nProgress: {idx}/{len(directories)}")
                print(f"  Processed: {self.import_stats['processed']}")
                print(f"  Skipped: {self.import_stats['skipped']}")
                print(f"  Errors: {self.import_stats['errors']}")
                print(f"  Total rows: {self.import_stats['rows_imported']:,}")

        # Final summary
        print("\n" + "="*80)
        print("IMPORT SUMMARY")
        print("="*80)
        print(f"Total directories: {self.import_stats['total_dirs']}")
        print(f"Successfully processed: {self.import_stats['processed']}")
        print(f"Skipped (already imported): {self.import_stats['skipped']}")
        print(f"Failed: {self.import_stats['errors']}")
        print(f"Total rows imported: {self.import_stats['rows_imported']:,}")
        print(f"\nFinished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Close connection
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

def main():
    """Main execution"""
    importer = EDINETImporter()

    try:
        importer.run_import()
    except KeyboardInterrupt:
        print("\n\n⚠️  Import interrupted by user")
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()