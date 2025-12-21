#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final CSV Import Script for EDINET Database
EDINETデータベースへの最終CSVインポートスクリプト

This script properly imports CSV data to the correct tables:
- edinet.financial_data (main data table)
- edinet.import_log (import tracking)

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
import time

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('final_import.log', encoding='utf-8')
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

class EDINETFinalImporter:
    def __init__(self):
        """Initialize importer"""
        self.conn = None
        self.cursor = None
        self.import_stats = {
            'total_dirs': 0,
            'processed': 0,
            'skipped': 0,
            'errors': 0,
            'rows_imported': 0,
            'start_time': datetime.now()
        }

    def connect_db(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            logging.info("✅ Connected to EDINET database")
            return True
        except Exception as e:
            logging.error(f"❌ Database connection failed: {e}")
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
        """Check if data already exists in edinet.financial_data"""
        try:
            self.cursor.execute("""
                SELECT COUNT(*)
                FROM edinet.financial_data
                WHERE company_code = %s AND source_file = %s
            """, (company_code, source_file))

            count = self.cursor.fetchone()[0]

            if count > 100:  # If significant data exists
                logging.info(f"  ⏭️  Already imported: {company_code} - {source_file} ({count} records)")
                return True

            return False

        except Exception as e:
            logging.warning(f"  ⚠️  Error checking import status: {e}")
            return False

    def find_largest_csv(self, directory: Path):
        """Find the largest CSV file (main financial data)"""
        csv_files = list(directory.glob("**/*.csv"))

        if not csv_files:
            return None

        # Sort by file size and return largest
        largest_csv = max(csv_files, key=lambda f: f.stat().st_size)
        size_mb = largest_csv.stat().st_size / (1024 * 1024)
        logging.info(f"  📄 Found CSV: {largest_csv.name} ({size_mb:.2f} MB)")

        return largest_csv

    def import_csv_data(self, csv_path: Path, info: dict):
        """Import CSV data to edinet.financial_data"""

        start_time = time.time()

        try:
            # Read CSV
            logging.info(f"  📖 Reading CSV...")
            df = pd.read_csv(csv_path, encoding='utf-16', sep='\t', low_memory=False)
            logging.info(f"  📊 Loaded {len(df)} rows")

            # Get company name from edinet_master
            self.cursor.execute("""
                SELECT company_name_jp
                FROM edinet_master
                WHERE edinet_code = %s
                LIMIT 1
            """, (info['edinet_code'],))

            result = self.cursor.fetchone()
            company_name = result[0] if result else None

            # Ensure company exists in edinet.companies
            if company_name:
                self.cursor.execute("""
                    INSERT INTO edinet.companies (company_code, company_name)
                    VALUES (%s, %s)
                    ON CONFLICT (company_code) DO
                    UPDATE SET company_name = EXCLUDED.company_name
                """, (info['edinet_code'], company_name))

            # Prepare data for import
            values = []
            for _, row in df.iterrows():
                # Extract numeric value if possible
                value_str = str(row.get('値', ''))
                value_numeric = None
                value_decimal = None

                if value_str and value_str != 'nan':
                    try:
                        # Remove commas and try conversion
                        clean_value = value_str.replace(',', '').replace('、', '')
                        if '.' in clean_value:
                            value_decimal = float(clean_value)
                        else:
                            value_numeric = int(clean_value)
                    except:
                        pass  # Keep as text only

                # Determine fiscal year from period label
                period_label = str(row.get('相対年度', ''))
                fiscal_year = info['fiscal_year']
                if '前期' in period_label:
                    fiscal_year -= 1
                elif '前々期' in period_label:
                    fiscal_year -= 2

                # Determine data category
                element_id = str(row.get('要素ID', ''))
                data_category = None
                if 'NetSales' in element_id or '売上' in str(row.get('項目名', '')):
                    data_category = 'Revenue'
                elif 'Profit' in element_id or '利益' in str(row.get('項目名', '')):
                    data_category = 'Profit'
                elif 'Asset' in element_id or '資産' in str(row.get('項目名', '')):
                    data_category = 'Assets'
                elif 'Liabilit' in element_id or '負債' in str(row.get('項目名', '')):
                    data_category = 'Liabilities'
                elif 'Equity' in element_id or '資本' in str(row.get('項目名', '')):
                    data_category = 'Equity'

                values.append((
                    info['edinet_code'],  # company_code
                    company_name,  # company_name
                    csv_path.name,  # source_file
                    element_id,  # element_id
                    row.get('項目名', ''),  # element_label
                    row.get('コンテキストID', ''),  # context_id
                    period_label,  # context_label
                    row.get('期間・時点', ''),  # period_type
                    period_label,  # period_label
                    row.get('単位', ''),  # unit_type
                    row.get('単位', ''),  # unit_label
                    value_str if value_str != 'nan' else None,  # value_text
                    value_numeric,  # value_numeric
                    value_decimal,  # value_decimal
                    fiscal_year,  # fiscal_year
                    None,  # period_start_date
                    info['fiscal_year_end'],  # period_end_date
                    datetime.now().date(),  # filing_date
                    data_category,  # data_category
                    None  # data_subcategory
                ))

            # Batch insert with ON CONFLICT DO NOTHING
            logging.info(f"  💾 Importing to database...")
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

            # Calculate duration
            duration = int(time.time() - start_time)

            # Record in edinet.import_log
            self.cursor.execute("""
                INSERT INTO edinet.import_log (
                    file_path, company_code, records_imported, records_skipped,
                    import_status, started_at, completed_at, duration_seconds
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                str(csv_path),
                info['edinet_code'],
                inserted_count,
                len(values) - inserted_count,
                'success',
                datetime.fromtimestamp(start_time),
                datetime.now(),
                duration
            ))

            self.conn.commit()

            logging.info(f"  ✅ Imported {inserted_count} new records (skipped {len(values) - inserted_count} duplicates)")
            self.import_stats['rows_imported'] += inserted_count
            self.import_stats['processed'] += 1

            return True

        except Exception as e:
            self.conn.rollback()
            logging.error(f"  ❌ Import failed: {e}")

            # Record failure in import_log
            try:
                self.cursor.execute("""
                    INSERT INTO edinet.import_log (
                        file_path, company_code, import_status, error_message,
                        started_at, completed_at, duration_seconds
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    str(csv_path) if csv_path else 'unknown',
                    info.get('edinet_code', ''),
                    'failed',
                    str(e)[:500],
                    datetime.fromtimestamp(start_time),
                    datetime.now(),
                    int(time.time() - start_time)
                ))
                self.conn.commit()
            except:
                pass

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
            self.import_stats['skipped'] += 1
            return False

        # Import CSV data
        return self.import_csv_data(csv_path, info)

    def run_import(self):
        """Run the complete import process"""

        print("="*80)
        print("FINAL EDINET CSV IMPORT TO DATABASE")
        print("="*80)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Source: {UNZIP_DIR}")
        print()

        # Connect to database
        if not self.connect_db():
            return

        # Get all directories
        directories = [d for d in UNZIP_DIR.iterdir() if d.is_dir()]
        self.import_stats['total_dirs'] = len(directories)

        logging.info(f"Found {len(directories)} directories to process\n")

        # Process each directory
        for idx, dir_path in enumerate(directories, 1):
            logging.info(f"\n[{idx}/{len(directories)}] " + "="*50)
            self.process_directory(dir_path)

            # Progress report every 10 directories
            if idx % 10 == 0:
                elapsed = (datetime.now() - self.import_stats['start_time']).total_seconds()
                rate = idx / elapsed if elapsed > 0 else 0
                remaining = (len(directories) - idx) / rate if rate > 0 else 0

                print(f"\n{'='*60}")
                print(f"PROGRESS: {idx}/{len(directories)} ({idx*100/len(directories):.1f}%)")
                print(f"  Processed: {self.import_stats['processed']}")
                print(f"  Skipped: {self.import_stats['skipped']}")
                print(f"  Errors: {self.import_stats['errors']}")
                print(f"  Total rows imported: {self.import_stats['rows_imported']:,}")
                print(f"  Estimated time remaining: {int(remaining/60)} minutes")
                print(f"{'='*60}\n")

        # Final summary
        total_time = (datetime.now() - self.import_stats['start_time']).total_seconds()

        print("\n" + "="*80)
        print("IMPORT COMPLETED")
        print("="*80)
        print(f"Total directories: {self.import_stats['total_dirs']}")
        print(f"Successfully processed: {self.import_stats['processed']}")
        print(f"Skipped (already imported): {self.import_stats['skipped']}")
        print(f"Failed: {self.import_stats['errors']}")
        print(f"Total rows imported: {self.import_stats['rows_imported']:,}")
        print(f"Total time: {int(total_time/60)} minutes {int(total_time%60)} seconds")
        print(f"\nFinished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)

        # Close database connection
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

def main():
    """Main execution"""
    importer = EDINETFinalImporter()

    try:
        importer.run_import()
    except KeyboardInterrupt:
        print("\n\n⚠️  Import interrupted by user")
        print(f"Processed {importer.import_stats['processed']} directories")
        print(f"Imported {importer.import_stats['rows_imported']:,} rows")
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()