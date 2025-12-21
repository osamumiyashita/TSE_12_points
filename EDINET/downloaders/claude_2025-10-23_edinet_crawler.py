#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Daily Incremental Crawler
日次増分クローラー（seqNumber追跡）

Purpose:
- Fetch documents.json with type=2 (metadata + document list)
- Track max seqNumber for incremental updates
- Handle current day incremental updates (1-5 minute intervals)
- Handle past day confirmation scans (after 00:10 JST)
- Track all status changes (legal_status, withdrawal, disclosure, docinfo_edit)

References:
- EDINET API v2 Specification
- pp.38-46: Document list API
- pp.48, 54: seqNumber tracking
- pp.56-69: Status transitions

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
from typing import List, Dict, Optional, Tuple
import logging
import json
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
    "subscription_key": os.getenv("EDINET_SUBSCRIPTION_KEY", ""),  # Set via environment
    "timeout": 60,
    "retry_count": 3,
    "retry_delay": 5,  # seconds
    "rate_limit_delay": 1  # seconds between API calls
}

# Crawler Configuration
CRAWLER_CONFIG = {
    "current_day_interval": 300,  # 5 minutes for current day polling
    "past_days_lookback": 365,    # Check past 1 year during daily confirmation
    "target_doc_types": ["120", "130"],  # 120=有報, 130=訂正有報
}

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
# API Functions
# ========================================

def fetch_documents_list(target_date: date, subscription_key: str) -> Optional[Dict]:
    """
    Fetch documents list from EDINET API

    Args:
        target_date: Target date for documents
        subscription_key: EDINET API subscription key

    Returns:
        API response JSON or None
    """
    url = f"{EDINET_API['base_url']}/documents.json"
    params = {
        "date": target_date.strftime("%Y-%m-%d"),
        "type": "2",  # 2 = メタデータ + 提出書類一覧
        "Subscription-Key": subscription_key
    }

    for attempt in range(EDINET_API['retry_count']):
        try:
            response = requests.get(url, params=params, timeout=EDINET_API['timeout'])
            response.raise_for_status()

            data = response.json()

            # Check for API errors
            if data.get("metadata", {}).get("status") != "200":
                logger.warning(
                    f"API returned status {data.get('metadata', {}).get('status')}: "
                    f"{data.get('metadata', {}).get('message')}"
                )
                return None

            return data

        except requests.exceptions.Timeout:
            logger.warning(f"Timeout on attempt {attempt + 1}/{EDINET_API['retry_count']}")
            if attempt < EDINET_API['retry_count'] - 1:
                time.sleep(EDINET_API['retry_delay'])
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            return None

    return None

# ========================================
# Database Functions
# ========================================

def get_max_seq_number(connection, target_date: date) -> int:
    """
    Get maximum seqNumber for a given date from database or cache

    Args:
        connection: Database connection
        target_date: Target date

    Returns:
        Maximum seqNumber (0 if none exists)
    """
    try:
        with connection.cursor() as cursor:
            # Check L1 cache first
            cursor.execute(
                "SELECT max_seq_number FROM t_cache_l1 WHERE cache_date = %s",
                (target_date,)
            )
            result = cursor.fetchone()

            if result:
                return result[0] or 0

            # Fallback to t_filing table
            cursor.execute(
                "SELECT COALESCE(MAX(seq_number), 0) FROM t_filing WHERE file_date = %s",
                (target_date,)
            )
            result = cursor.fetchone()

            return result[0] if result else 0

    except Exception as e:
        logger.error(f"Error getting max seq number: {e}")
        return 0

def update_l1_cache(connection, target_date: date, max_seq: int,
                    process_datetime: datetime, doc_count: int):
    """
    Update L1 cache with latest metadata

    Args:
        connection: Database connection
        target_date: Target date
        max_seq: Maximum seqNumber
        process_datetime: Process datetime from API
        doc_count: Document count
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO t_cache_l1 (
                    cache_date, max_seq_number, process_datetime, document_count, last_updated
                ) VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (cache_date) DO UPDATE SET
                    max_seq_number = EXCLUDED.max_seq_number,
                    process_datetime = EXCLUDED.process_datetime,
                    document_count = EXCLUDED.document_count,
                    last_updated = CURRENT_TIMESTAMP
            """, (target_date, max_seq, process_datetime, doc_count))

            connection.commit()

    except Exception as e:
        logger.error(f"Error updating L1 cache: {e}")
        connection.rollback()

def upsert_filing(connection, file_date: date, document: Dict) -> bool:
    """
    Upsert filing metadata into t_filing table

    Args:
        connection: Database connection
        file_date: File date (縦覧日)
        document: Document metadata from API

    Returns:
        True if successful
    """
    try:
        # Parse datetime fields
        submit_dt = None
        if document.get('submitDateTime'):
            try:
                submit_dt = datetime.fromisoformat(document['submitDateTime'].replace('Z', '+00:00'))
            except:
                pass

        ope_dt = None
        if document.get('opeDateTime'):
            try:
                ope_dt = datetime.fromisoformat(document['opeDateTime'].replace('Z', '+00:00'))
            except:
                pass

        # Parse date fields
        period_start = None
        period_end = None
        if document.get('periodStart'):
            try:
                period_start = datetime.strptime(document['periodStart'], '%Y-%m-%d').date()
            except:
                pass

        if document.get('periodEnd'):
            try:
                period_end = datetime.strptime(document['periodEnd'], '%Y-%m-%d').date()
            except:
                pass

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO t_filing (
                    file_date, seq_number, doc_id, edinet_code, sec_code, jcn,
                    filer_name, ordinance_code, form_code, doc_type_code,
                    period_start, period_end, submit_dt, doc_description,
                    parent_doc_id, withdrawal_status, docinfo_edit_status,
                    disclosure_status, xbrl_flag, pdf_flag, attach_doc_flag,
                    english_doc_flag, csv_flag, legal_status, ope_dt, process_dt,
                    created_at, updated_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s,
                    CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                )
                ON CONFLICT (doc_id) DO UPDATE SET
                    withdrawal_status = EXCLUDED.withdrawal_status,
                    docinfo_edit_status = EXCLUDED.docinfo_edit_status,
                    disclosure_status = EXCLUDED.disclosure_status,
                    legal_status = EXCLUDED.legal_status,
                    ope_dt = EXCLUDED.ope_dt,
                    process_dt = EXCLUDED.process_dt,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                file_date,
                document.get('seqNumber'),
                document.get('docID'),
                document.get('edinetCode'),
                document.get('secCode'),
                document.get('JCN'),
                document.get('filerName'),
                document.get('ordinanceCode'),
                document.get('formCode'),
                document.get('docTypeCode'),
                period_start,
                period_end,
                submit_dt,
                document.get('docDescription'),
                document.get('parentDocID'),
                document.get('withdrawalStatus', '0'),
                document.get('docInfoEditStatus', '0'),
                document.get('disclosureStatus', '0'),
                document.get('xbrlFlag', '0'),
                document.get('pdfFlag', '0'),
                document.get('attachDocFlag', '0'),
                document.get('englishDocFlag', '0'),
                document.get('csvFlag', '0'),
                document.get('legalStatus', '1'),
                ope_dt,
                datetime.now()  # process_dt = now (when we processed it)
            ))

        return True

    except Exception as e:
        logger.error(f"Error upserting filing {document.get('docID')}: {e}")
        return False

def process_documents_batch(connection, file_date: date, documents: List[Dict],
                            min_seq: int) -> Tuple[int, int, int]:
    """
    Process a batch of documents

    Args:
        connection: Database connection
        file_date: File date
        documents: List of document metadata
        min_seq: Minimum seqNumber to process (for incremental)

    Returns:
        Tuple of (total, inserted, target_docs)
    """
    total = 0
    inserted = 0
    target_docs = 0

    for doc in documents:
        seq_number = doc.get('seqNumber', 0)

        # Skip if below minimum seq (already processed)
        if seq_number <= min_seq:
            continue

        total += 1

        # Upsert to database
        if upsert_filing(connection, file_date, doc):
            inserted += 1

            # Check if this is a target document (有報/訂正有報)
            if doc.get('docTypeCode') in CRAWLER_CONFIG['target_doc_types']:
                # Check if it's retrievable
                if (doc.get('xbrlFlag') == '1' and
                    doc.get('legalStatus') in ['1', '2'] and
                    doc.get('withdrawalStatus') != '2'):

                    target_docs += 1

                    # Initialize document status for fetcher queue
                    try:
                        with connection.cursor() as cursor:
                            cursor.execute("""
                                INSERT INTO t_document_status (
                                    doc_id, fetch_status, created_at, updated_at
                                ) VALUES (%s, 'pending', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                                ON CONFLICT (doc_id) DO NOTHING
                            """, (doc.get('docID'),))
                    except Exception as e:
                        logger.debug(f"Error initializing doc status: {e}")

    connection.commit()

    return total, inserted, target_docs

# ========================================
# Crawler Functions
# ========================================

def crawl_current_day(connection, subscription_key: str) -> Dict:
    """
    Crawl current day documents (incremental update)

    Args:
        connection: Database connection
        subscription_key: EDINET API subscription key

    Returns:
        Statistics dictionary
    """
    today = date.today()
    logger.info(f"\n{'='*60}")
    logger.info(f"Current Day Crawl: {today}")
    logger.info(f"{'='*60}")

    # Get current max seqNumber
    current_max_seq = get_max_seq_number(connection, today)
    logger.info(f"Current max seqNumber: {current_max_seq}")

    # Fetch documents
    data = fetch_documents_list(today, subscription_key)

    if not data:
        logger.warning("No data received from API")
        return {"status": "failed"}

    # Process metadata
    metadata = data.get('metadata', {})
    resultset = metadata.get('resultset', {})
    process_datetime_str = metadata.get('processDateTime', '')

    try:
        process_datetime = datetime.fromisoformat(process_datetime_str.replace('Z', '+00:00'))
    except:
        process_datetime = datetime.now()

    total_count = resultset.get('count', 0)
    logger.info(f"Total documents in API response: {total_count}")
    logger.info(f"Process DateTime: {process_datetime}")

    # Process documents
    results = data.get('results', [])

    if not results:
        logger.info("No new documents")
        return {
            "status": "success",
            "date": today,
            "total": 0,
            "new": 0,
            "target": 0
        }

    # Find new max seqNumber
    new_max_seq = max((doc.get('seqNumber', 0) for doc in results), default=current_max_seq)

    # Process only new documents
    total, inserted, target_docs = process_documents_batch(
        connection, today, results, current_max_seq
    )

    # Update L1 cache
    update_l1_cache(connection, today, new_max_seq, process_datetime, total_count)

    logger.info(f"✓ Processed: {total} new documents")
    logger.info(f"✓ Inserted/Updated: {inserted} records")
    logger.info(f"✓ Target documents (有報): {target_docs}")
    logger.info(f"✓ New max seqNumber: {new_max_seq}")

    return {
        "status": "success",
        "date": today,
        "total": total,
        "new": inserted,
        "target": target_docs,
        "max_seq": new_max_seq
    }

def crawl_past_days(connection, subscription_key: str,
                    days_back: int = 7) -> Dict:
    """
    Crawl past days for confirmation and status updates

    This handles:
    - Daily confirmation after 00:10 JST (files are regenerated)
    - Status transitions (legal_status, withdrawal, disclosure, docinfo_edit)

    Args:
        connection: Database connection
        subscription_key: EDINET API subscription key
        days_back: Number of days to look back

    Returns:
        Statistics dictionary
    """
    logger.info(f"\n{'='*60}")
    logger.info(f"Past Days Confirmation Scan")
    logger.info(f"{'='*60}")

    end_date = date.today() - timedelta(days=1)  # Yesterday
    start_date = end_date - timedelta(days=days_back)

    logger.info(f"Scanning from {start_date} to {end_date}")

    total_processed = 0
    total_updated = 0
    dates_scanned = 0

    current_date = start_date

    while current_date <= end_date:
        logger.info(f"\nScanning: {current_date}")

        # Fetch documents for this date
        data = fetch_documents_list(current_date, subscription_key)

        if data:
            results = data.get('results', [])
            metadata = data.get('metadata', {})

            # Process all documents (not just incremental, as files are regenerated)
            total, inserted, target_docs = process_documents_batch(
                connection, current_date, results, min_seq=-1  # Process all
            )

            total_processed += total
            total_updated += inserted
            dates_scanned += 1

            logger.info(f"  {total} documents, {inserted} updated, {target_docs} targets")

            # Update L1 cache
            process_datetime_str = metadata.get('processDateTime', '')
            try:
                process_datetime = datetime.fromisoformat(process_datetime_str.replace('Z', '+00:00'))
            except:
                process_datetime = datetime.now()

            if results:
                max_seq = max((doc.get('seqNumber', 0) for doc in results), default=0)
                update_l1_cache(connection, current_date, max_seq, process_datetime, len(results))

        else:
            logger.warning(f"  No data for {current_date}")

        # Rate limiting
        time.sleep(EDINET_API['rate_limit_delay'])

        current_date += timedelta(days=1)

    logger.info(f"\n✓ Scanned {dates_scanned} dates")
    logger.info(f"✓ Processed {total_processed} documents")
    logger.info(f"✓ Updated {total_updated} records")

    return {
        "status": "success",
        "dates_scanned": dates_scanned,
        "total_processed": total_processed,
        "total_updated": total_updated
    }

def crawl_date_range(connection, subscription_key: str,
                    start_date: date, end_date: date) -> Dict:
    """
    Crawl a specific date range (for initial backfill)

    Args:
        connection: Database connection
        subscription_key: EDINET API subscription key
        start_date: Start date
        end_date: End date

    Returns:
        Statistics dictionary
    """
    logger.info(f"\n{'='*60}")
    logger.info(f"Date Range Crawl: {start_date} to {end_date}")
    logger.info(f"{'='*60}")

    total_processed = 0
    total_updated = 0
    total_targets = 0
    dates_scanned = 0

    current_date = start_date

    while current_date <= end_date:
        logger.info(f"\nCrawling: {current_date}")

        # Fetch documents
        data = fetch_documents_list(current_date, subscription_key)

        if data:
            results = data.get('results', [])
            metadata = data.get('metadata', {})

            # Process all documents
            total, inserted, target_docs = process_documents_batch(
                connection, current_date, results, min_seq=-1
            )

            total_processed += total
            total_updated += inserted
            total_targets += target_docs
            dates_scanned += 1

            logger.info(f"  {total} documents, {inserted} inserted/updated, {target_docs} targets")

            # Update L1 cache
            process_datetime_str = metadata.get('processDateTime', '')
            try:
                process_datetime = datetime.fromisoformat(process_datetime_str.replace('Z', '+00:00'))
            except:
                process_datetime = datetime.now()

            if results:
                max_seq = max((doc.get('seqNumber', 0) for doc in results), default=0)
                update_l1_cache(connection, current_date, max_seq, process_datetime, len(results))

        else:
            logger.warning(f"  No data for {current_date}")

        # Rate limiting
        time.sleep(EDINET_API['rate_limit_delay'])

        current_date += timedelta(days=1)

    logger.info(f"\n✓ Scanned {dates_scanned} dates")
    logger.info(f"✓ Processed {total_processed} documents")
    logger.info(f"✓ Inserted/Updated {total_updated} records")
    logger.info(f"✓ Target documents: {total_targets}")

    return {
        "status": "success",
        "dates_scanned": dates_scanned,
        "total_processed": total_processed,
        "total_updated": total_updated,
        "total_targets": total_targets
    }

# ========================================
# Main Function
# ========================================

def main():
    """Main execution function"""

    print("=" * 80)
    print("EDINET Daily Incremental Crawler")
    print("=" * 80)
    print()

    # Check for subscription key
    if not EDINET_API['subscription_key']:
        logger.error("EDINET_SUBSCRIPTION_KEY not set in environment")
        logger.error("Please set it before running this script")
        sys.exit(1)

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        logger.info(f"✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        sys.exit(1)

    try:
        # Choose operation mode
        print("\nSelect operation mode:")
        print("1. Current day incremental update")
        print("2. Past days confirmation scan (last 7 days)")
        print("3. Date range crawl (backfill)")
        print("4. Continuous monitoring (not implemented yet)")

        choice = input("\nEnter choice (1-4): ").strip()

        if choice == "1":
            stats = crawl_current_day(conn, EDINET_API['subscription_key'])

        elif choice == "2":
            days = input("How many days back? (default: 7): ").strip()
            days_back = int(days) if days.isdigit() else 7
            stats = crawl_past_days(conn, EDINET_API['subscription_key'], days_back)

        elif choice == "3":
            start = input("Start date (YYYY-MM-DD): ").strip()
            end = input("End date (YYYY-MM-DD, default: today): ").strip()

            try:
                start_date = datetime.strptime(start, "%Y-%m-%d").date()
                end_date = datetime.strptime(end, "%Y-%m-%d").date() if end else date.today()

                stats = crawl_date_range(conn, EDINET_API['subscription_key'], start_date, end_date)

            except ValueError:
                logger.error("Invalid date format")
                sys.exit(1)

        else:
            logger.error("Invalid choice")
            sys.exit(1)

        # Summary
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(json.dumps(stats, indent=2, default=str))

        # Database statistics
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM t_filing")
            total_filings = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) FROM t_filing
                WHERE doc_type_code IN ('120', '130')
                AND xbrl_flag = '1'
                AND legal_status IN ('1', '2')
                AND withdrawal_status != '2'
            """)
            retrievable_reports = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) FROM t_document_status
                WHERE fetch_status = 'pending'
            """)
            pending_fetch = cursor.fetchone()[0]

        print(f"\nDatabase Statistics:")
        print(f"  Total filings: {total_filings:,}")
        print(f"  Retrievable reports (有報): {retrievable_reports:,}")
        print(f"  Pending fetch: {pending_fetch:,}")

    except KeyboardInterrupt:
        logger.info("\n\nInterrupted by user")

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        conn.close()
        logger.info("\n✓ Crawler completed")

if __name__ == "__main__":
    main()
