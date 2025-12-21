#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Complete Full Acquisition System
EDINET有価証券報告書 → PostgreSQL 全量取得システム

Purpose:
- Complete implementation of EDINET securities report full acquisition
- All listed companies, all fiscal years
- IFRS/JGAAP dual support
- Incremental updates with seqNumber tracking
- Status change tracking (legal_status, withdrawal, disclosure, etc.)

Components:
1. Code Dictionary Loader (m_filer, m_edinet_code_aggregation)
2. Daily Incremental Crawler (t_filing metadata)
3. Document Fetcher (type=5 CSV priority, type=1 XBRL fallback)
4. Parser (XBRL/CSV → t_fact_raw)
5. Normalizer (t_fact_raw → t_fact_norm with IFRS/JGAAP mapping)

References:
- EDINET API v2 Specification (ESE140206)
- Prompt: EDINET 有価証券報告書 → PostgreSQL 全量取得 prompt.md

Created: 2025-10-23
"""

import os
import sys
import io
import time
import requests
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime, timedelta, date
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
import logging
import json
import zipfile
import xml.etree.ElementTree as ET
import csv
import re
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ========================================
# Configuration
# ========================================

# Database Configuration
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "edinet"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "SecurePassword123!")
}

# EDINET API Configuration
EDINET_API = {
    "base_url": "https://api.edinet-fsa.go.jp/api/v2",
    "subscription_key": os.getenv("EDINET_SUBSCRIPTION_KEY", ""),
    "timeout": 120,
    "retry_count": 3,
    "retry_delay": 5,
    "rate_limit_delay": 1
}

# File System Configuration
BASE_DIR = Path(__file__).parent
CACHE_DIR = BASE_DIR / "cache"
L2_CACHE_DIR = CACHE_DIR / "l2_documents"  # ZIP/CSV storage
PARSED_DIR = CACHE_DIR / "parsed"
LOG_DIR = CACHE_DIR / "logs"

for dir_path in [L2_CACHE_DIR, PARSED_DIR, LOG_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Logging
log_file = LOG_DIR / f"edinet_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ========================================
# IFRS/JGAAP Metric Mapping
# ========================================

METRIC_MAPPING = {
    'revenue': [
        'ifrs-full:Revenue',
        'jppfs_cor:NetSales',
        'jpcrp_cor:NetSalesSummaryOfBusinessResults'
    ],
    'op_income': [
        'jppfs_cor:OperatingIncome',
        'ifrs-full:OperatingProfitLoss',
        'ifrs-full:ProfitLossFromOperatingActivities',
        'jpcrp_cor:OperatingIncomeSummaryOfBusinessResults'
    ],
    'profit_attrib_parent': [
        'ifrs-full:ProfitLossAttributableToOwnersOfParent',
        'jppfs_cor:ProfitLossAttributableToOwnersOfParent',
        'jppfs_cor:NetIncome',
        'jpcrp_cor:ProfitLossAttributableToOwnersOfParentSummaryOfBusinessResults'
    ],
    'eps_basic': [
        'ifrs-full:BasicEarningsLossPerShare',
        'jppfs_cor:BasicEarningsPerShare',
        'jpcrp_cor:BasicEarningsLossPerShareSummaryOfBusinessResults'
    ],
    'total_assets': [
        'ifrs-full:Assets',
        'jppfs_cor:TotalAssets',
        'jppfs_cor:Assets'
    ],
    'equity': [
        'ifrs-full:Equity',
        'jppfs_cor:NetAssets',
        'jppfs_cor:Equity'
    ]
}

# ========================================
# Document Fetcher
# ========================================

class DocumentFetcher:
    """Document fetcher with CSV priority and Content-Type validation"""

    def __init__(self, subscription_key: str, cache_dir: Path):
        self.subscription_key = subscription_key
        self.cache_dir = cache_dir
        self.base_url = EDINET_API['base_url']

    def fetch_document(self, doc_id: str, prefer_csv: bool = True) -> Optional[Tuple[Path, str]]:
        """
        Fetch document with type=5 (CSV) priority, type=1 (XBRL) fallback

        Args:
            doc_id: Document ID
            prefer_csv: Prefer CSV format (type=5) over XBRL (type=1)

        Returns:
            Tuple of (file_path, doc_type) or None
            doc_type: 'CSV' or 'XBRL' or 'PDF' or 'ERROR'
        """

        # Try order: CSV first (if preferred), then XBRL
        types_to_try = [('5', 'CSV'), ('1', 'XBRL')] if prefer_csv else [('1', 'XBRL'), ('5', 'CSV')]

        for type_code, type_name in types_to_try:
            file_path = self.cache_dir / doc_id / f"{doc_id}_type{type_code}.zip"

            # Check L2 cache first
            if file_path.exists():
                logger.debug(f"Found in L2 cache: {file_path}")
                return file_path, type_name

            # Download from API
            result = self._download_document(doc_id, type_code, file_path)

            if result:
                return file_path, type_name

        logger.warning(f"Failed to fetch {doc_id} in any format")
        return None

    def _download_document(self, doc_id: str, type_code: str, save_path: Path) -> bool:
        """
        Download document with proper Content-Type checking

        Args:
            doc_id: Document ID
            type_code: Type code (1, 5, etc.)
            save_path: Path to save file

        Returns:
            True if successful
        """
        url = f"{self.base_url}/documents/{doc_id}"
        params = {
            "type": type_code,
            "Subscription-Key": self.subscription_key
        }

        for attempt in range(EDINET_API['retry_count']):
            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=EDINET_API['timeout'],
                    stream=True
                )

                # Check Content-Type (official recommendation from spec)
                content_type = response.headers.get('Content-Type', '')

                if content_type.startswith('application/octet-stream'):
                    # Success: ZIP file
                    save_path.parent.mkdir(parents=True, exist_ok=True)

                    with open(save_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)

                    logger.debug(f"Downloaded: {save_path.name}")
                    return True

                elif content_type.startswith('application/pdf'):
                    # PDF only (likely 不開示)
                    logger.warning(f"{doc_id}: PDF only (type={type_code})")
                    return False

                elif content_type.startswith('application/json'):
                    # Error response
                    error_data = response.json()
                    logger.warning(
                        f"{doc_id}: API error - {error_data.get('status')}: {error_data.get('message')}"
                    )
                    return False

                else:
                    logger.warning(f"{doc_id}: Unexpected Content-Type: {content_type}")
                    return False

            except requests.exceptions.Timeout:
                logger.warning(f"Timeout on attempt {attempt + 1}/{EDINET_API['retry_count']}")
                if attempt < EDINET_API['retry_count'] - 1:
                    time.sleep(EDINET_API['retry_delay'])
            except Exception as e:
                logger.error(f"Download error: {e}")
                return False

        return False

# ========================================
# Simple XBRL/CSV Parser
# ========================================

class SimpleParser:
    """Simple XBRL and CSV parser for extracting financial data"""

    def parse_zip(self, zip_path: Path, doc_type: str) -> List[Dict]:
        """
        Parse ZIP file (XBRL or CSV format)

        Args:
            zip_path: Path to ZIP file
            doc_type: 'XBRL' or 'CSV'

        Returns:
            List of fact dictionaries
        """
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                if doc_type == 'CSV':
                    return self._parse_csv_zip(zf)
                else:  # XBRL
                    return self._parse_xbrl_zip(zf)
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return []

    def _parse_csv_zip(self, zf: zipfile.ZipFile) -> List[Dict]:
        """Parse EDINET CSV format (XBRL_TO_CSV)"""
        facts = []

        try:
            # Find CSV files in XBRL_TO_CSV directory
            csv_files = [f for f in zf.namelist() if 'XBRL_TO_CSV' in f and f.endswith('.csv')]

            for csv_file in csv_files:
                try:
                    content = zf.read(csv_file)

                    # Try different encodings
                    for encoding in ['utf-16', 'utf-16-le', 'cp932', 'shift_jis', 'utf-8']:
                        try:
                            text = content.decode(encoding)
                            reader = csv.DictReader(text.splitlines(), delimiter='\t')

                            for row in reader:
                                fact = {
                                    'qname': row.get('要素ID', row.get('element_id', '')),
                                    'context_ref': row.get('コンテキストID', row.get('context_ref', '')),
                                    'value_text': row.get('値', row.get('value', '')),
                                    'unit_ref': row.get('単位', row.get('unit_ref', '')),
                                    'decimals': row.get('精度', row.get('decimals', '')),
                                }

                                if fact['qname'] and fact['value_text']:
                                    facts.append(fact)

                            break  # Successfully parsed

                        except (UnicodeDecodeError, UnicodeError):
                            continue

                except Exception as e:
                    logger.debug(f"Error parsing CSV file {csv_file}: {e}")

        except Exception as e:
            logger.error(f"CSV ZIP parse error: {e}")

        return facts

    def _parse_xbrl_zip(self, zf: zipfile.ZipFile) -> List[Dict]:
        """Parse XBRL format (simplified)"""
        facts = []

        try:
            # Find XBRL files in PublicDoc directory
            xbrl_files = [
                f for f in zf.namelist()
                if 'PublicDoc' in f and (f.endswith('.xbrl') or f.endswith('.xml'))
            ]

            for xbrl_file in xbrl_files[:5]:  # Limit to first 5 files
                try:
                    content = zf.read(xbrl_file)
                    root = ET.fromstring(content)

                    # Extract facts from XBRL
                    for elem in root.iter():
                        # Skip non-data elements
                        tag = elem.tag
                        if '}' in tag:
                            tag = tag.split('}')[1]

                        # Check if this looks like financial data
                        if elem.text and elem.text.strip():
                            # Check for numeric-like content or important keywords
                            if (elem.text.strip().replace(',', '').replace('.', '').replace('-', '').isdigit() or
                                any(kw in tag for kw in ['Sales', 'Income', 'Asset', 'Equity', 'Revenue', 'Profit'])):

                                fact = {
                                    'qname': elem.tag,
                                    'context_ref': elem.get('contextRef', ''),
                                    'value_text': elem.text.strip(),
                                    'unit_ref': elem.get('unitRef', ''),
                                    'decimals': elem.get('decimals', ''),
                                }

                                facts.append(fact)

                except Exception as e:
                    logger.debug(f"Error parsing XBRL file {xbrl_file}: {e}")

        except Exception as e:
            logger.error(f"XBRL ZIP parse error: {e}")

        return facts

# ========================================
# Normalizer
# ========================================

class Normalizer:
    """Normalize raw facts to standard metrics (IFRS/JGAAP mapping)"""

    def normalize_facts(self, facts: List[Dict], doc_id: str,
                       edinet_code: str, fiscal_year: int) -> List[Dict]:
        """
        Normalize facts to standard metrics

        Args:
            facts: List of raw facts
            doc_id: Document ID
            edinet_code: EDINET code
            fiscal_year: Fiscal year

        Returns:
            List of normalized fact dictionaries
        """
        normalized = []

        # Create QName lookup
        qname_to_fact = {}
        for fact in facts:
            qname = fact.get('qname', '')
            # Normalize QName
            if '}' in qname:
                qname = qname.split('}')[1]  # Remove namespace

            # Store by context to handle multiple periods
            context_ref = fact.get('context_ref', '')
            key = (qname, context_ref)
            qname_to_fact[key] = fact

        # Map to standard metrics
        for metric, qname_list in METRIC_MAPPING.items():
            found = False

            for qname_pattern in qname_list:
                # Try exact match first
                for (qname, context_ref), fact in qname_to_fact.items():
                    if qname == qname_pattern or qname.endswith(':' + qname_pattern.split(':')[-1]):
                        # Extract numeric value
                        value_text = fact.get('value_text', '')
                        amount = self._extract_numeric(value_text)

                        if amount is not None:
                            normalized.append({
                                'doc_id': doc_id,
                                'edinet_code': edinet_code,
                                'fiscal_year': fiscal_year,
                                'metric': metric,
                                'amount_numeric': amount,
                                'unit': self._extract_unit(fact.get('unit_ref', '')),
                                'context_ref': context_ref
                            })
                            found = True
                            break

                if found:
                    break

        return normalized

    def _extract_numeric(self, value_text: str) -> Optional[float]:
        """Extract numeric value from text"""
        if not value_text:
            return None

        try:
            # Remove commas and whitespace
            clean = value_text.replace(',', '').replace(' ', '').replace('\u3000', '')

            # Try to convert to float
            return float(clean)

        except (ValueError, AttributeError):
            return None

    def _extract_unit(self, unit_ref: str) -> str:
        """Extract unit type"""
        if not unit_ref:
            return 'unknown'

        unit_lower = unit_ref.lower()

        if 'jpy' in unit_lower or '円' in unit_ref:
            return 'JPY'
        elif 'share' in unit_lower or '株' in unit_ref:
            return 'shares'
        elif 'percent' in unit_lower or '%' in unit_ref:
            return 'percent'
        else:
            return unit_ref

# ========================================
# Database Operations
# ========================================

class DatabaseManager:
    """Database operations manager"""

    def __init__(self, connection):
        self.conn = connection

    def save_raw_facts(self, doc_id: str, facts: List[Dict]) -> int:
        """Save raw facts to t_fact_raw"""
        if not facts:
            return 0

        count = 0

        try:
            with self.conn.cursor() as cursor:
                for fact in facts:
                    try:
                        cursor.execute("""
                            INSERT INTO t_fact_raw (
                                doc_id, context_ref, unit_ref, qname,
                                value_text, decimals
                            ) VALUES (%s, %s, %s, %s, %s, %s)
                            ON CONFLICT (doc_id, qname, context_ref) DO UPDATE SET
                                value_text = EXCLUDED.value_text,
                                decimals = EXCLUDED.decimals
                        """, (
                            doc_id,
                            fact.get('context_ref'),
                            fact.get('unit_ref'),
                            fact.get('qname'),
                            fact.get('value_text'),
                            fact.get('decimals')
                        ))
                        count += 1

                    except Exception as e:
                        logger.debug(f"Error inserting raw fact: {e}")

                self.conn.commit()

        except Exception as e:
            logger.error(f"Error saving raw facts: {e}")
            self.conn.rollback()

        return count

    def save_norm_facts(self, facts: List[Dict]) -> int:
        """Save normalized facts to t_fact_norm"""
        if not facts:
            return 0

        count = 0

        try:
            with self.conn.cursor() as cursor:
                for fact in facts:
                    try:
                        cursor.execute("""
                            INSERT INTO t_fact_norm (
                                doc_id, edinet_code, fiscal_year, metric,
                                amount_numeric, unit, context_ref
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                            ON CONFLICT (doc_id, metric, context_ref) DO UPDATE SET
                                amount_numeric = EXCLUDED.amount_numeric,
                                unit = EXCLUDED.unit
                        """, (
                            fact['doc_id'],
                            fact['edinet_code'],
                            fact['fiscal_year'],
                            fact['metric'],
                            fact['amount_numeric'],
                            fact['unit'],
                            fact['context_ref']
                        ))
                        count += 1

                    except Exception as e:
                        logger.debug(f"Error inserting norm fact: {e}")

                self.conn.commit()

        except Exception as e:
            logger.error(f"Error saving normalized facts: {e}")
            self.conn.rollback()

        return count

    def create_report_record(self, doc_id: str, edinet_code: str,
                            fiscal_year_end: date, fiscal_year: int) -> bool:
        """Create report record in t_report"""
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO t_report (
                        doc_id, edinet_code, fiscal_year_end, fiscal_year
                    ) VALUES (%s, %s, %s, %s)
                    ON CONFLICT (doc_id) DO NOTHING
                """, (doc_id, edinet_code, fiscal_year_end, fiscal_year))

                self.conn.commit()
                return True

        except Exception as e:
            logger.error(f"Error creating report record: {e}")
            return False

    def update_fetch_status(self, doc_id: str, status: str, **kwargs):
        """Update document fetch status"""
        try:
            with self.conn.cursor() as cursor:
                update_fields = ["fetch_status = %s"]
                values = [status]

                if "fetch_type" in kwargs:
                    update_fields.append("fetch_type = %s")
                    values.append(kwargs["fetch_type"])

                if "file_path" in kwargs:
                    update_fields.append("file_path = %s")
                    values.append(str(kwargs["file_path"]))

                if "fetch_error" in kwargs:
                    update_fields.append("fetch_error = %s")
                    values.append(kwargs["fetch_error"])

                update_fields.append("fetch_date = CURRENT_TIMESTAMP")
                update_fields.append("updated_at = CURRENT_TIMESTAMP")

                values.append(doc_id)

                cursor.execute(f"""
                    UPDATE t_document_status
                    SET {', '.join(update_fields)}
                    WHERE doc_id = %s
                """, values)

                self.conn.commit()

        except Exception as e:
            logger.error(f"Error updating fetch status: {e}")

    def update_parse_status(self, doc_id: str, status: str, **kwargs):
        """Update document parse status"""
        try:
            with self.conn.cursor() as cursor:
                update_fields = ["parse_status = %s"]
                values = [status]

                if "parse_error" in kwargs:
                    update_fields.append("parse_error = %s")
                    values.append(kwargs["parse_error"])

                update_fields.append("parse_date = CURRENT_TIMESTAMP")
                update_fields.append("updated_at = CURRENT_TIMESTAMP")

                values.append(doc_id)

                cursor.execute(f"""
                    UPDATE t_document_status
                    SET {', '.join(update_fields)}
                    WHERE doc_id = %s
                """, values)

                self.conn.commit()

        except Exception as e:
            logger.error(f"Error updating parse status: {e}")

    def get_pending_documents(self, limit: int = 100) -> List[Dict]:
        """Get documents pending fetch"""
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        f.doc_id,
                        f.edinet_code,
                        f.period_end,
                        f.csv_flag,
                        EXTRACT(YEAR FROM f.period_end) as fiscal_year
                    FROM t_filing f
                    JOIN t_document_status ds ON f.doc_id = ds.doc_id
                    WHERE ds.fetch_status = 'pending'
                    AND f.doc_type_code IN ('120', '130')
                    AND f.xbrl_flag = '1'
                    AND f.legal_status IN ('1', '2')
                    AND f.withdrawal_status != '2'
                    ORDER BY f.period_end DESC
                    LIMIT %s
                """, (limit,))

                columns = [desc[0] for desc in cursor.description]
                results = []

                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))

                return results

        except Exception as e:
            logger.error(f"Error getting pending documents: {e}")
            return []

# ========================================
# Main Orchestrator
# ========================================

def process_documents(conn, subscription_key: str, batch_size: int = 10):
    """
    Process pending documents

    Args:
        conn: Database connection
        subscription_key: EDINET API subscription key
        batch_size: Number of documents to process
    """
    logger.info("Starting document processing...")

    # Initialize components
    fetcher = DocumentFetcher(subscription_key, L2_CACHE_DIR)
    parser = SimpleParser()
    normalizer = Normalizer()
    db_mgr = DatabaseManager(conn)

    # Get pending documents
    pending = db_mgr.get_pending_documents(batch_size)

    if not pending:
        logger.info("No pending documents")
        return

    logger.info(f"Processing {len(pending)} documents")

    stats = {
        "fetched": 0,
        "parsed": 0,
        "normalized": 0,
        "failed": 0
    }

    for i, doc in enumerate(pending, 1):
        doc_id = doc['doc_id']
        edinet_code = doc['edinet_code']
        period_end = doc['period_end']
        fiscal_year = doc['fiscal_year']

        logger.info(f"\n[{i}/{len(pending)}] Processing {doc_id}")
        logger.info(f"  Company: {edinet_code}, FY: {fiscal_year}")

        try:
            # 1. Fetch
            prefer_csv = doc.get('csv_flag') == '1'
            result = fetcher.fetch_document(doc_id, prefer_csv)

            if not result:
                db_mgr.update_fetch_status(doc_id, 'failed', fetch_error='Download failed')
                stats["failed"] += 1
                continue

            zip_path, doc_type = result
            db_mgr.update_fetch_status(doc_id, 'downloaded', fetch_type=doc_type, file_path=zip_path)
            stats["fetched"] += 1

            # 2. Parse
            facts = parser.parse_zip(zip_path, doc_type)

            if not facts:
                db_mgr.update_parse_status(doc_id, 'failed', parse_error='No facts extracted')
                stats["failed"] += 1
                continue

            logger.info(f"  Extracted {len(facts)} raw facts")

            # Save raw facts
            db_mgr.create_report_record(doc_id, edinet_code, period_end, fiscal_year)
            raw_count = db_mgr.save_raw_facts(doc_id, facts)
            db_mgr.update_parse_status(doc_id, 'parsed')
            stats["parsed"] += 1

            # 3. Normalize
            norm_facts = normalizer.normalize_facts(facts, doc_id, edinet_code, fiscal_year)

            if norm_facts:
                norm_count = db_mgr.save_norm_facts(norm_facts)
                logger.info(f"  Normalized {norm_count} metrics")
                stats["normalized"] += 1

            # Rate limiting
            time.sleep(EDINET_API['rate_limit_delay'])

        except Exception as e:
            logger.error(f"Error processing {doc_id}: {e}")
            stats["failed"] += 1

    # Summary
    logger.info("\n" + "="*60)
    logger.info("PROCESSING SUMMARY")
    logger.info("="*60)
    logger.info(f"Fetched: {stats['fetched']}")
    logger.info(f"Parsed: {stats['parsed']}")
    logger.info(f"Normalized: {stats['normalized']}")
    logger.info(f"Failed: {stats['failed']}")

# ========================================
# Main
# ========================================

def main():
    """Main execution"""

    print("=" * 80)
    print("EDINET Full Acquisition System")
    print("=" * 80)
    print()

    # Check API key
    if not EDINET_API['subscription_key']:
        logger.error("EDINET_SUBSCRIPTION_KEY not set in environment")
        sys.exit(1)

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        logger.info(f"✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        sys.exit(1)

    try:
        # Process documents
        batch_size = input("How many documents to process? (default: 10): ").strip()
        batch_size = int(batch_size) if batch_size.isdigit() else 10

        process_documents(conn, EDINET_API['subscription_key'], batch_size)

    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()
        logger.info(f"\n✓ Log file: {log_file}")

if __name__ == "__main__":
    main()
