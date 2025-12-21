#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Securities Report Processor and Importer
有価証券報告書処理・インポートシステム

This script processes securities report ZIP files from edinet_downloads/zip directory,
extracts XBRL/CSV data, and imports them into the PostgreSQL database.

Created: 2025-10-26
Location: /edinet/importers/
"""

import os
import sys
import io
import time
import json
import zipfile
import shutil
import re
import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import logging
import xml.etree.ElementTree as ET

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

# ========================================
# Configuration
# ========================================

# File System Configuration
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
EDINET_DOWNLOADS_DIR = BASE_DIR / "edinet_downloads"
ZIP_DIR = EDINET_DOWNLOADS_DIR / "zip"
UNZIP_DIR = EDINET_DOWNLOADS_DIR / "unzip"
PARSED_DIR = EDINET_DOWNLOADS_DIR / "parsed"
LOG_DIR = EDINET_DOWNLOADS_DIR / "logs"
PROCESSED_LIST_FILE = EDINET_DOWNLOADS_DIR / "claude_2025-10-26_processed_securities.json"

# Create necessary directories
for dir_path in [UNZIP_DIR, PARSED_DIR, LOG_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Logging Configuration
log_file = LOG_DIR / f"claude_2025-10-26_securities_import_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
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
# Helper Functions
# ========================================

def load_processed_files() -> Dict:
    """Load the list of already processed files"""
    if PROCESSED_LIST_FILE.exists():
        try:
            with open(PROCESSED_LIST_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"processed": [], "failed": [], "metadata": {}}
    return {"processed": [], "failed": [], "metadata": {}}

def save_processed_files(processed_data: Dict):
    """Save the list of processed files"""
    with open(PROCESSED_LIST_FILE, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)

def extract_info_from_filename(filename: str) -> Dict:
    """
    Extract company and period information from filename
    Formats:
    - {securities_code}_{edinet_code}_yuho_{year}-{month}.zip
    - Csv_Search_{datetime}.zip
    """
    # Pattern 1: Company-specific format
    pattern1 = r"(\d+)_([A-Z]\d+)_yuho_(\d{4})-(\d{2})\.zip"
    match = re.match(pattern1, filename)
    if match:
        return {
            "type": "securities_report",
            "securities_code": match.group(1),
            "edinet_code": match.group(2),
            "fiscal_year": int(match.group(3)),
            "fiscal_month": int(match.group(4)),
            "fiscal_year_end": f"{match.group(3)}-{match.group(4)}-01"
        }

    # Pattern 2: Bulk CSV download
    pattern2 = r"Csv_Search_(\d{8})_(\d{6})\.zip"
    match = re.match(pattern2, filename)
    if match:
        return {
            "type": "bulk_csv",
            "download_date": match.group(1),
            "download_time": match.group(2)
        }

    return {"type": "unknown", "filename": filename}

def extract_zip_file(zip_path: Path) -> Optional[Path]:
    """Extract a ZIP file and return extraction directory"""
    try:
        extract_dir = UNZIP_DIR / zip_path.stem
        extract_dir.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)

        logger.info(f"✓ Extracted: {zip_path.name}")
        return extract_dir
    except Exception as e:
        logger.error(f"✗ Failed to extract {zip_path.name}: {e}")
        return None

def find_xbrl_csv_files(directory: Path) -> Tuple[List[Path], List[Path]]:
    """Find XBRL and CSV files in directory"""
    xbrl_files = list(directory.glob("**/*.xbrl"))
    csv_files = []

    # Common EDINET CSV locations
    csv_patterns = [
        "**/XBRL_TO_CSV/*.csv",
        "**/*.csv",
        "**/PublicDoc/*.csv"
    ]

    for pattern in csv_patterns:
        found = list(directory.glob(pattern))
        if found:
            csv_files.extend(found)
            break

    return xbrl_files, csv_files

def parse_csv_file(csv_path: Path) -> Optional[pd.DataFrame]:
    """Parse EDINET CSV file"""
    encodings = ['utf-16', 'utf-16-le', 'utf-8-sig', 'shift-jis', 'cp932', 'utf-8']

    for encoding in encodings:
        try:
            # Try tab-separated
            df = pd.read_csv(csv_path, encoding=encoding, sep='\t', low_memory=False)
            if len(df.columns) > 1:
                logger.info(f"✓ Parsed CSV: {csv_path.name} ({len(df)} rows)")
                return df

            # Try comma-separated
            df = pd.read_csv(csv_path, encoding=encoding, sep=',', low_memory=False)
            if len(df.columns) > 1:
                logger.info(f"✓ Parsed CSV: {csv_path.name} ({len(df)} rows)")
                return df
        except:
            continue

    return None

def parse_xbrl_file(xbrl_path: Path) -> List[Dict]:
    """Parse XBRL file for financial data"""
    data = []

    try:
        tree = ET.parse(xbrl_path)
        root = tree.getroot()

        # Extract namespace
        namespaces = {
            'xbrli': 'http://www.xbrl.org/2003/instance',
            'jppfs_cor': 'http://disclosure.edinet-fsa.go.jp/jppfs/cor/2024-02-01'
        }

        # Extract financial elements
        for elem in root.iter():
            if elem.text and elem.text.strip():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag

                # Filter for financial data
                if any(keyword in tag.lower() for keyword in
                       ['sales', 'revenue', 'income', 'asset', 'liability',
                        'equity', 'cash', 'profit', 'loss']):

                    data.append({
                        'element_id': tag,
                        'element_name_jp': tag,
                        'value': elem.text.strip(),
                        'context_ref': elem.get('contextRef', ''),
                        'unit_ref': elem.get('unitRef', ''),
                        'decimals': elem.get('decimals', ''),
                        'period_type': 'instant' if 'instant' in elem.get('contextRef', '').lower() else 'duration'
                    })
    except Exception as e:
        logger.warning(f"Failed to parse XBRL: {e}")

    return data

def extract_metadata_from_csv(df: pd.DataFrame, file_info: Dict) -> Dict:
    """Extract metadata from CSV dataframe"""
    metadata = file_info.copy()

    # Try to extract EDINET code from data
    if 'edinet_code' in df.columns:
        codes = df['edinet_code'].dropna().unique()
        if len(codes) > 0:
            metadata['edinet_code'] = codes[0]

    # Try to extract fiscal year end
    if 'fiscal_year_end' in df.columns:
        dates = df['fiscal_year_end'].dropna().unique()
        if len(dates) > 0:
            metadata['fiscal_year_end'] = dates[0]

    # Extract submission date
    if 'submission_date' in df.columns:
        dates = df['submission_date'].dropna().unique()
        if len(dates) > 0:
            metadata['submission_date'] = dates[0]

    return metadata

# ========================================
# Database Functions
# ========================================

def get_connection():
    """Get database connection"""
    return psycopg2.connect(**DB_CONFIG)

def ensure_company_exists(conn, edinet_code: str, securities_code: str = None):
    """Ensure company exists in edinet_master table"""
    with conn.cursor() as cursor:
        # Check if company exists
        cursor.execute(
            "SELECT COUNT(*) FROM edinet_master WHERE edinet_code = %s",
            (edinet_code,)
        )

        if cursor.fetchone()[0] == 0:
            # Add basic company record
            cursor.execute("""
                INSERT INTO edinet_master (edinet_code, securities_code, is_current)
                VALUES (%s, %s, true)
                ON CONFLICT (edinet_code) DO NOTHING
            """, (edinet_code, securities_code))
            conn.commit()
            logger.info(f"Added company: {edinet_code}")

def import_to_database(conn, df: pd.DataFrame, metadata: Dict) -> int:
    """Import dataframe to financial_reports table"""
    try:
        # Clean data
        df = df.where(pd.notnull(df), None)

        # Ensure required columns
        if 'element_id' not in df.columns and 'element_name_jp' not in df.columns:
            logger.warning("No financial elements found in data")
            return 0

        # Add metadata to dataframe
        df['edinet_code'] = metadata.get('edinet_code', '')
        df['securities_code'] = metadata.get('securities_code', '')
        df['fiscal_year_end'] = metadata.get('fiscal_year_end')
        df['submission_date'] = metadata.get('submission_date')

        # Ensure company exists
        if metadata.get('edinet_code'):
            ensure_company_exists(conn,
                                 metadata['edinet_code'],
                                 metadata.get('securities_code'))

        # Import records
        records_imported = 0
        with conn.cursor() as cursor:
            for _, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT INTO financial_reports (
                            edinet_code, securities_code, fiscal_year_end,
                            submission_date, element_id, element_name_jp,
                            period_type, period_label_jp, context_ref,
                            unit_ref, unit_type, decimals, value
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        row.get('edinet_code', ''),
                        row.get('securities_code', ''),
                        row.get('fiscal_year_end'),
                        row.get('submission_date'),
                        str(row.get('element_id', ''))[:500],
                        str(row.get('element_name_jp', ''))[:500],
                        str(row.get('period_type', ''))[:100],
                        str(row.get('period_label_jp', ''))[:200],
                        str(row.get('context_ref', ''))[:200],
                        str(row.get('unit_ref', ''))[:100],
                        str(row.get('unit_type', ''))[:50],
                        str(row.get('decimals', ''))[:10],
                        str(row.get('value', ''))
                    ))
                    records_imported += 1
                except Exception as e:
                    # Skip duplicate or problematic records
                    pass

            conn.commit()

        return records_imported

    except Exception as e:
        logger.error(f"Import failed: {e}")
        conn.rollback()
        return 0

def record_import_history(conn, file_info: Dict, status: str, records: int = 0, error: str = None):
    """Record import operation in import_history table"""
    with conn.cursor() as cursor:
        cursor.execute("""
            INSERT INTO import_history (
                file_name, import_type, import_date,
                edinet_code, securities_code, fiscal_year_end,
                records_imported, status, error_message,
                created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            file_info.get('filename', ''),
            'securities_report',
            datetime.now(),
            file_info.get('edinet_code', ''),
            file_info.get('securities_code', ''),
            file_info.get('fiscal_year_end'),
            records,
            status,
            error[:500] if error else None,
            'securities_report_processor'
        ))
        conn.commit()

# ========================================
# Main Processing Function
# ========================================

def process_zip_file(zip_path: Path, conn, processed_data: Dict) -> bool:
    """Process a single ZIP file"""
    filename = zip_path.name

    logger.info(f"\n{'='*60}")
    logger.info(f"Processing: {filename}")

    # Check if already processed
    if filename in processed_data["processed"]:
        logger.info("Already processed, skipping...")
        return True

    # Extract file information
    file_info = extract_info_from_filename(filename)
    file_info['filename'] = filename

    try:
        # Extract ZIP file
        extract_dir = extract_zip_file(zip_path)
        if not extract_dir:
            processed_data["failed"].append(filename)
            record_import_history(conn, file_info, "failed",
                                 error="Failed to extract ZIP")
            return False

        # Find data files
        xbrl_files, csv_files = find_xbrl_csv_files(extract_dir)

        total_records = 0

        # Process CSV files first (preferred)
        if csv_files:
            logger.info(f"Found {len(csv_files)} CSV file(s)")

            for csv_file in csv_files[:5]:  # Process up to 5 CSV files
                df = parse_csv_file(csv_file)
                if df is not None and not df.empty:
                    # Extract metadata
                    metadata = extract_metadata_from_csv(df, file_info)

                    # Import to database
                    records = import_to_database(conn, df, metadata)
                    total_records += records

        # If no CSV or no data, try XBRL
        if total_records == 0 and xbrl_files:
            logger.info(f"Found {len(xbrl_files)} XBRL file(s)")

            all_data = []
            for xbrl_file in xbrl_files[:3]:  # Process up to 3 XBRL files
                data = parse_xbrl_file(xbrl_file)
                all_data.extend(data)

            if all_data:
                df = pd.DataFrame(all_data)
                records = import_to_database(conn, df, file_info)
                total_records = records

        # Record results
        if total_records > 0:
            logger.info(f"✓ Imported {total_records} records")
            processed_data["processed"].append(filename)
            processed_data["metadata"][filename] = {
                **file_info,
                "records_imported": total_records,
                "import_date": datetime.now().isoformat()
            }
            record_import_history(conn, file_info, "success", total_records)
            return True
        else:
            logger.warning(f"No data extracted from {filename}")
            processed_data["failed"].append(filename)
            record_import_history(conn, file_info, "no_data")
            return False

    except Exception as e:
        logger.error(f"Error processing {filename}: {e}")
        processed_data["failed"].append(filename)
        record_import_history(conn, file_info, "error", error=str(e))
        return False

# ========================================
# Main Execution
# ========================================

def main():
    """Main execution function"""

    print("=" * 80)
    print("EDINET Securities Report Processor")
    print("有価証券報告書処理システム")
    print("=" * 80)
    print(f"\nSource: {ZIP_DIR}")
    print(f"Database: {DB_CONFIG['database']}")
    print(f"Log: {log_file}")
    print("=" * 80)

    # Load processing history
    processed_data = load_processed_files()
    logger.info(f"Previously processed: {len(processed_data['processed'])} files")
    logger.info(f"Previously failed: {len(processed_data['failed'])} files")

    # Connect to database
    try:
        conn = get_connection()
        logger.info(f"✓ Connected to database")
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        sys.exit(1)

    try:
        # List ZIP files
        zip_files = list(ZIP_DIR.glob("*.zip"))
        logger.info(f"\nFound {len(zip_files)} ZIP files")

        if not zip_files:
            logger.warning("No ZIP files to process")
            return

        # Process statistics
        stats = {
            "total": len(zip_files),
            "processed": 0,
            "skipped": 0,
            "failed": 0,
            "new": 0
        }

        # Process each file
        for zip_file in zip_files:
            if zip_file.name in processed_data["processed"]:
                stats["skipped"] += 1
                continue

            success = process_zip_file(zip_file, conn, processed_data)

            if success:
                stats["processed"] += 1
                stats["new"] += 1
            else:
                stats["failed"] += 1

            # Save progress
            save_processed_files(processed_data)

            # Small delay
            time.sleep(0.5)

        # Summary
        print("\n" + "=" * 80)
        print("PROCESSING SUMMARY")
        print("=" * 80)
        print(f"Total ZIP files: {stats['total']}")
        print(f"Newly processed: {stats['new']}")
        print(f"Previously processed: {stats['skipped']}")
        print(f"Failed: {stats['failed']}")

        # Database summary
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(DISTINCT edinet_code) as companies,
                       COUNT(*) as total_records
                FROM financial_reports
            """)
            companies, records = cursor.fetchone()

            print(f"\nDatabase Status:")
            print(f"  Total companies: {companies}")
            print(f"  Total records: {records:,}")

            # Recent imports
            cursor.execute("""
                SELECT file_name, records_imported, status, import_date
                FROM import_history
                WHERE import_type = 'securities_report'
                ORDER BY import_date DESC
                LIMIT 5
            """)

            recent = cursor.fetchall()
            if recent:
                print("\nRecent Imports:")
                for file, records, status, date in recent:
                    print(f"  {file[:40]:40} | {records:6} records | {status}")

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        conn.close()
        logger.info("\n✓ Process completed")
        logger.info(f"Log saved to: {log_file}")

if __name__ == "__main__":
    main()