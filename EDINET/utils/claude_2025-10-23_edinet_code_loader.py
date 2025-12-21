#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Code Dictionary Loader
EDINETコードリスト・集約一覧の取得とDB反映

Purpose:
- Load EDINET code list from official fixed links
- Load EDINET code aggregation list (abolished → successor mapping)
- Update m_filer and m_edinet_code_aggregation tables

References:
- EDINET API v2 Specification pp.70-71, 85-86
- Fixed URLs for code lists

Created: 2025-10-23
"""

import os
import sys
import io
import requests
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
import zipfile
import csv

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ========================================
# Configuration
# ========================================

# Database Configuration (load from .env)
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "edinet"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "SecurePassword123!")
}

# EDINET Code List URLs (Fixed links from specification)
EDINET_URLS = {
    "code_list": "https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelists/EdinetcodeDlInfo.zip",
    "aggregation": "https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelists/Edinetcode.zip"
}

# File paths
BASE_DIR = Path(__file__).parent
CACHE_DIR = BASE_DIR / "cache" / "code_lists"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ========================================
# Download Functions
# ========================================

def download_code_list(url: str, save_path: Path) -> bool:
    """
    Download EDINET code list ZIP file

    Args:
        url: URL to download
        save_path: Path to save file

    Returns:
        True if successful
    """
    try:
        logger.info(f"Downloading from {url}")
        response = requests.get(url, timeout=60, stream=True)
        response.raise_for_status()

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        logger.info(f"✓ Downloaded: {save_path.name} ({save_path.stat().st_size:,} bytes)")
        return True

    except Exception as e:
        logger.error(f"Download failed: {e}")
        return False

def extract_zip(zip_path: Path, extract_dir: Path) -> Optional[Path]:
    """
    Extract ZIP file and return path to CSV

    Args:
        zip_path: Path to ZIP file
        extract_dir: Directory to extract to

    Returns:
        Path to extracted CSV file
    """
    try:
        extract_dir.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)

        # Find CSV file
        csv_files = list(extract_dir.glob("*.csv"))
        if csv_files:
            logger.info(f"✓ Extracted: {csv_files[0].name}")
            return csv_files[0]
        else:
            logger.error("No CSV file found in ZIP")
            return None

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return None

# ========================================
# Parser Functions
# ========================================

def parse_code_list_csv(csv_path: Path) -> List[Dict]:
    """
    Parse EDINET code list CSV (EdinetcodeDlInfo.csv)

    Expected columns (from specification):
    - EDINETコード
    - 提出者種別
    - 上場区分
    - 連結の有無
    - 資本金
    - 決算日
    - 提出者名
    - 提出者名（英字）
    - 提出者名（ヨミ）
    - 所在地
    - 提出者業種
    - 証券コード
    - 提出者法人番号

    Args:
        csv_path: Path to CSV file

    Returns:
        List of filer dictionaries
    """
    filers = []

    try:
        # Try different encodings
        encodings = ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig']

        for encoding in encodings:
            try:
                with open(csv_path, 'r', encoding=encoding) as f:
                    reader = csv.DictReader(f)

                    for row in reader:
                        # Map CSV columns to our schema
                        edinet_code = row.get('EDINETコード', '').strip()
                        if not edinet_code:
                            continue

                        filer = {
                            'edinet_code': edinet_code,
                            'filer_name': row.get('提出者名', '').strip(),
                            'filer_name_en': row.get('提出者名（英字）', '').strip(),
                            'sec_code': row.get('証券コード', '').strip() or None,
                            'jcn': row.get('提出者法人番号', '').strip() or None,
                            'filer_type': row.get('提出者種別', '').strip(),
                            'listed_flag': row.get('上場区分', '').strip() in ['上場', 'Listed'],
                            'industry_code': row.get('提出者業種', '').strip() or None
                        }

                        filers.append(filer)

                logger.info(f"✓ Parsed {len(filers)} filers from {csv_path.name} (encoding: {encoding})")
                return filers

            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.error(f"Error with encoding {encoding}: {e}")
                continue

        logger.error("Could not parse CSV with any encoding")
        return []

    except Exception as e:
        logger.error(f"Failed to parse code list: {e}")
        return []

def parse_aggregation_csv(csv_path: Path) -> List[Dict]:
    """
    Parse EDINET code aggregation CSV (Edinetcode.csv)

    Expected columns:
    - 処理日
    - 廃止EDINETコード
    - 継続EDINETコード

    Args:
        csv_path: Path to CSV file

    Returns:
        List of aggregation records
    """
    aggregations = []

    try:
        encodings = ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig']

        for encoding in encodings:
            try:
                with open(csv_path, 'r', encoding=encoding) as f:
                    reader = csv.DictReader(f)

                    for row in reader:
                        process_date = row.get('処理日', '').strip()
                        abolished = row.get('廃止EDINETコード', '').strip()
                        successor = row.get('継続EDINETコード', '').strip()

                        if process_date and abolished and successor:
                            # Parse date (format: YYYYMMDD)
                            try:
                                date_obj = datetime.strptime(process_date, '%Y%m%d').date()
                            except:
                                try:
                                    date_obj = datetime.strptime(process_date, '%Y-%m-%d').date()
                                except:
                                    continue

                            aggregations.append({
                                'process_date': date_obj,
                                'abolished_code': abolished,
                                'successor_code': successor
                            })

                logger.info(f"✓ Parsed {len(aggregations)} aggregation records (encoding: {encoding})")
                return aggregations

            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.error(f"Error with encoding {encoding}: {e}")
                continue

        return aggregations

    except Exception as e:
        logger.error(f"Failed to parse aggregation list: {e}")
        return []

# ========================================
# Database Functions
# ========================================

def upsert_filers(connection, filers: List[Dict]) -> Tuple[int, int]:
    """
    Upsert filers into m_filer table

    Args:
        connection: Database connection
        filers: List of filer dictionaries

    Returns:
        Tuple of (inserted, updated) counts
    """
    if not filers:
        return 0, 0

    inserted = 0
    updated = 0

    try:
        with connection.cursor() as cursor:
            for filer in filers:
                cursor.execute("""
                    INSERT INTO m_filer (
                        edinet_code, filer_name, filer_name_en, sec_code, jcn,
                        filer_type, listed_flag, industry_code, updated_at
                    ) VALUES (
                        %(edinet_code)s, %(filer_name)s, %(filer_name_en)s,
                        %(sec_code)s, %(jcn)s, %(filer_type)s,
                        %(listed_flag)s, %(industry_code)s, CURRENT_TIMESTAMP
                    )
                    ON CONFLICT (edinet_code) DO UPDATE SET
                        filer_name = EXCLUDED.filer_name,
                        filer_name_en = EXCLUDED.filer_name_en,
                        sec_code = EXCLUDED.sec_code,
                        jcn = EXCLUDED.jcn,
                        filer_type = EXCLUDED.filer_type,
                        listed_flag = EXCLUDED.listed_flag,
                        industry_code = EXCLUDED.industry_code,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING (xmax = 0) AS inserted
                """, filer)

                result = cursor.fetchone()
                if result and result[0]:
                    inserted += 1
                else:
                    updated += 1

            connection.commit()

        logger.info(f"✓ Filers: {inserted} inserted, {updated} updated")
        return inserted, updated

    except Exception as e:
        logger.error(f"Failed to upsert filers: {e}")
        connection.rollback()
        return 0, 0

def upsert_aggregations(connection, aggregations: List[Dict]) -> Tuple[int, int]:
    """
    Upsert aggregations into m_edinet_code_aggregation table

    Args:
        connection: Database connection
        aggregations: List of aggregation dictionaries

    Returns:
        Tuple of (inserted, updated) counts
    """
    if not aggregations:
        return 0, 0

    inserted = 0
    updated = 0

    try:
        with connection.cursor() as cursor:
            for agg in aggregations:
                # Check if successor code exists in m_filer
                cursor.execute(
                    "SELECT COUNT(*) FROM m_filer WHERE edinet_code = %s",
                    (agg['successor_code'],)
                )

                if cursor.fetchone()[0] == 0:
                    logger.warning(
                        f"Skipping aggregation: successor code {agg['successor_code']} not in m_filer"
                    )
                    continue

                cursor.execute("""
                    INSERT INTO m_edinet_code_aggregation (
                        process_date, abolished_code, successor_code
                    ) VALUES (
                        %(process_date)s, %(abolished_code)s, %(successor_code)s
                    )
                    ON CONFLICT (process_date, abolished_code) DO UPDATE SET
                        successor_code = EXCLUDED.successor_code
                    RETURNING (xmax = 0) AS inserted
                """, agg)

                result = cursor.fetchone()
                if result and result[0]:
                    inserted += 1
                else:
                    updated += 1

            connection.commit()

        logger.info(f"✓ Aggregations: {inserted} inserted, {updated} updated")
        return inserted, updated

    except Exception as e:
        logger.error(f"Failed to upsert aggregations: {e}")
        connection.rollback()
        return 0, 0

# ========================================
# Main Function
# ========================================

def main():
    """Main execution function"""

    print("=" * 80)
    print("EDINET Code Dictionary Loader")
    print("=" * 80)
    print()

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        logger.info(f"✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        sys.exit(1)

    try:
        # ========================================
        # 1. Load EDINET Code List
        # ========================================
        logger.info("\n[1/4] Downloading EDINET code list...")

        code_list_zip = CACHE_DIR / "EdinetcodeDlInfo.zip"
        if download_code_list(EDINET_URLS['code_list'], code_list_zip):

            logger.info("[2/4] Extracting and parsing code list...")
            extract_dir = CACHE_DIR / "code_list"
            csv_path = extract_zip(code_list_zip, extract_dir)

            if csv_path:
                filers = parse_code_list_csv(csv_path)

                if filers:
                    logger.info("[3/4] Updating database with filer information...")
                    inserted, updated = upsert_filers(conn, filers)

                    # Statistics
                    with conn.cursor() as cursor:
                        cursor.execute("SELECT COUNT(*) FROM m_filer")
                        total = cursor.fetchone()[0]

                        cursor.execute("SELECT COUNT(*) FROM m_filer WHERE listed_flag = TRUE")
                        listed = cursor.fetchone()[0]

                    logger.info(f"✓ Total filers in database: {total:,}")
                    logger.info(f"✓ Listed companies: {listed:,}")

        # ========================================
        # 2. Load EDINET Code Aggregation List
        # ========================================
        logger.info("\n[4/4] Downloading EDINET code aggregation list...")

        aggregation_zip = CACHE_DIR / "Edinetcode.zip"
        if download_code_list(EDINET_URLS['aggregation'], aggregation_zip):

            logger.info("Extracting and parsing aggregation list...")
            extract_dir = CACHE_DIR / "aggregation"
            csv_path = extract_zip(aggregation_zip, extract_dir)

            if csv_path:
                aggregations = parse_aggregation_csv(csv_path)

                if aggregations:
                    logger.info("Updating database with aggregation information...")
                    inserted, updated = upsert_aggregations(conn, aggregations)

                    # Statistics
                    with conn.cursor() as cursor:
                        cursor.execute("SELECT COUNT(*) FROM m_edinet_code_aggregation")
                        total = cursor.fetchone()[0]

                    logger.info(f"✓ Total aggregation records: {total:,}")

        # ========================================
        # Summary
        # ========================================
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)

        with conn.cursor() as cursor:
            # Filer statistics
            cursor.execute("""
                SELECT
                    filer_type,
                    COUNT(*) as count,
                    COUNT(*) FILTER (WHERE listed_flag = TRUE) as listed_count
                FROM m_filer
                GROUP BY filer_type
                ORDER BY count DESC
                LIMIT 10
            """)

            print("\nTop Filer Types:")
            print(f"{'Type':<30} {'Total':<10} {'Listed':<10}")
            print("-" * 50)
            for row in cursor.fetchall():
                print(f"{row[0]:<30} {row[1]:<10} {row[2]:<10}")

            # Securities code statistics
            cursor.execute("""
                SELECT COUNT(*) FROM m_filer
                WHERE sec_code IS NOT NULL AND sec_code != ''
            """)
            sec_count = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) FROM m_filer
                WHERE jcn IS NOT NULL AND jcn != ''
            """)
            jcn_count = cursor.fetchone()[0]

            print(f"\nCompanies with Securities Code: {sec_count:,}")
            print(f"Companies with JCN (法人番号): {jcn_count:,}")

        logger.info("\n✓ Code dictionary update completed")

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        conn.close()

if __name__ == "__main__":
    main()
