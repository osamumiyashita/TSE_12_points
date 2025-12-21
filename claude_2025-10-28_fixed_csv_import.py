#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fixed CSV Import Script for EDINET Data
Corrected to use edinet_code instead of company_code
"""

import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import logging
from datetime import datetime
import re
import sys
import io

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('import_log.txt', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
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

# Path configuration
BASE_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
UNZIP_DIR = os.path.join(BASE_DIR, "edinet_downloads", "unzip")

def connect_db():
    """Create database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        logging.info("✅ Connected to EDINET database")
        return conn
    except Exception as e:
        logging.error(f"❌ Failed to connect to database: {e}")
        sys.exit(1)

def check_if_already_imported(cursor, edinet_code, source_file):
    """Check if file has already been imported"""
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM public.import_history
            WHERE file_name = %s AND status = 'success'
        """, (source_file,))
        count = cursor.fetchone()[0]
        return count > 0
    except Exception as e:
        logging.warning(f"  ⚠️  Error checking import status: {e}")
        return False

def import_csv_data(csv_path, directory_name, conn):
    """Import CSV data into database"""
    cursor = conn.cursor()

    try:
        # Parse directory name for EDINET code
        match = re.match(r'(\d+)_([A-Z]\d+)_yuho_(\d{4})-(\d{2})', directory_name)
        if not match:
            logging.warning(f"  ⚠️  Cannot parse directory name: {directory_name}")
            return False

        securities_code = match.group(1)
        edinet_code = match.group(2)

        # Check if already imported
        if check_if_already_imported(cursor, edinet_code, directory_name):
            logging.info(f"  ⏭️  Already imported, skipping")
            return False

        # Read CSV file
        logging.info(f"  📖 Reading CSV...")
        df = pd.read_csv(csv_path, encoding='utf-16', sep='\t')
        logging.info(f"  📊 Loaded {len(df):,} rows")

        # Prepare data for insert
        data = []
        for _, row in df.iterrows():
            # Transform value
            value = str(row.get('値', ''))
            value_numeric = None
            value_decimal = None

            if value and value != 'nan':
                # Try to parse as number
                clean_value = value.replace(',', '')
                try:
                    if '.' in clean_value:
                        value_decimal = float(clean_value)
                    else:
                        value_numeric = int(clean_value)
                except:
                    pass

            # Get fiscal year
            fiscal_year = None
            context_ref = row.get('コンテキストID', '')
            if '_' in context_ref:
                year_part = context_ref.split('_')[-1]
                if year_part.isdigit() and len(year_part) == 4:
                    fiscal_year = int(year_part)

            # Parse fiscal_year_end from directory name (YYYY-MM format)
            fiscal_year_end = None
            if match:
                year = match.group(3)
                month = match.group(4)
                # Create a date for fiscal year end (using last day would be better but using 01 for now)
                fiscal_year_end = f"{year}-{month}-01"

            data.append((
                edinet_code,                           # edinet_code
                fiscal_year_end,                        # fiscal_year_end
                datetime.now().date(),                  # submission_date
                row.get('要素ID', ''),                 # element_id
                row.get('項目名', ''),                 # element_name_jp
                row.get('期間・時点', ''),            # period_type
                row.get('相対年度', ''),              # period_label_jp
                context_ref,                            # context_ref
                row.get('ユニットID', ''),           # unit_ref
                row.get('単位', ''),                  # unit_type
                value                                   # value
            ))

        # Insert data into PUBLIC schema financial_reports table
        insert_sql = """
            INSERT INTO public.financial_reports (
                edinet_code, fiscal_year_end, submission_date,
                element_id, element_name_jp, period_type,
                period_label_jp, context_ref, unit_ref,
                unit_type, value
            ) VALUES %s
            ON CONFLICT DO NOTHING
        """

        execute_values(cursor, insert_sql, data, page_size=1000)
        inserted = cursor.rowcount

        # Log the import
        cursor.execute("""
            INSERT INTO public.import_history (
                file_name, edinet_code, records_imported,
                status, created_by
            ) VALUES (%s, %s, %s, %s, %s)
        """, (
            directory_name,
            edinet_code,
            inserted,
            'success',
            'csv_import_script'
        ))

        conn.commit()
        logging.info(f"  ✅ Imported {inserted:,} records (skipped {len(data)-inserted:,} duplicates)")
        return True

    except Exception as e:
        conn.rollback()
        logging.error(f"  ❌ Import failed: {e}")

        # Log the failed import
        try:
            cursor.execute("""
                INSERT INTO public.import_history (
                    file_name, edinet_code, records_imported,
                    status, created_by
                ) VALUES (%s, %s, %s, %s, %s)
            """, (
                directory_name,
                edinet_code if 'edinet_code' in locals() else 'UNKNOWN',
                0,
                'failed',
                'csv_import_script'
            ))
            conn.commit()
        except:
            pass

        return False

def main():
    """Main import process"""
    # Connect to database
    conn = connect_db()

    # Get all directories
    directories = [d for d in os.listdir(UNZIP_DIR)
                  if os.path.isdir(os.path.join(UNZIP_DIR, d))]

    logging.info(f"Found {len(directories)} directories to process\n")

    # Process each directory
    successful = 0
    failed = 0
    skipped = 0

    for i, directory in enumerate(directories, 1):
        logging.info(f"\n[{i}/{len(directories)}] {'='*50}")
        logging.info(f"\n📁 Processing: {directory}")

        # Look for CSV file
        csv_dir = os.path.join(UNZIP_DIR, directory, "XBRL_TO_CSV")
        if not os.path.exists(csv_dir):
            logging.warning(f"  ⚠️  No XBRL_TO_CSV directory found")
            skipped += 1
            continue

        csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
        if not csv_files:
            logging.warning(f"  ⚠️  No CSV files found")
            skipped += 1
            continue

        # Select the LARGEST CSV file by size (not by name)
        csv_files_with_size = [(f, os.path.getsize(os.path.join(csv_dir, f))) for f in csv_files]
        largest_csv = max(csv_files_with_size, key=lambda x: x[1])
        csv_file = largest_csv[0]
        csv_path = os.path.join(csv_dir, csv_file)

        # Show file info
        file_size = os.path.getsize(csv_path) / (1024 * 1024)
        logging.info(f"  📄 Found CSV: {csv_file} ({file_size:.2f} MB)")

        # Import the data
        if import_csv_data(csv_path, directory, conn):
            successful += 1
        else:
            failed += 1

        # Progress update every 100 directories
        if i % 100 == 0:
            logging.info(f"\n{'='*60}")
            logging.info(f"Progress: {i}/{len(directories)} ({i*100/len(directories):.1f}%)")
            logging.info(f"Successful: {successful}, Failed: {failed}, Skipped: {skipped}")
            logging.info(f"{'='*60}\n")

    # Final summary
    logging.info("\n" + "="*60)
    logging.info("IMPORT COMPLETE")
    logging.info("="*60)
    logging.info(f"Total directories: {len(directories)}")
    logging.info(f"✅ Successful: {successful}")
    logging.info(f"❌ Failed: {failed}")
    logging.info(f"⏭️ Skipped: {skipped}")

    # Close database connection
    conn.close()

if __name__ == "__main__":
    main()