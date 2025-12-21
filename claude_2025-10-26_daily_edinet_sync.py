#!/usr/bin/env python3
"""
EDINET Daily Sync System
Automatically checks, downloads, and imports latest EDINET data

This script:
1. Checks the latest data in database
2. If data is old (>1 year), checks EDINET API for new reports
3. Downloads new securities reports
4. Imports them to PostgreSQL database

Designed to run daily at midnight JST (00:00)
Created: 2025-10-26
"""

import os
import sys
import io
import json
import time
import requests
import psycopg2
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
import logging
from typing import Optional, Dict, List

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load environment
load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Setup logging
log_file = LOG_DIR / f"edinet_daily_sync_{datetime.now().strftime('%Y%m%d')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Configuration
DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

EDINET_API_KEY = os.getenv('EDINET_API_KEY')
EDINET_API_BASE = "https://disclosure.edinet-fsa.go.jp/api/v2"
DOWNLOAD_DIR = BASE_DIR / "edinet_downloads" / "zip"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Target companies list
CODE_CSV = BASE_DIR / "edinet_downloads" / "code.csv"

# Thresholds
DATA_AGE_THRESHOLD_DAYS = 365  # Check for new data if latest is >1 year old
MAX_DOWNLOADS_PER_RUN = 100  # Limit downloads per run


class EDINETDailySync:
    """Main orchestration class for EDINET daily sync"""

    def __init__(self):
        self.db_conn = None
        self.latest_db_date = None
        self.new_reports_count = 0
        self.downloaded_count = 0
        self.imported_count = 0
        self.target_securities_codes = set()  # Securities codes from code.csv

    def refresh_target_companies(self) -> bool:
        """Refresh target_companies table from code.csv"""
        try:
            logger.info("Refreshing target companies from code.csv...")

            # Load codes from CSV
            codes = []
            with open(CODE_CSV, 'r', encoding='utf-8') as f:
                for line in f:
                    code = line.strip()
                    if code:
                        codes.append(code)
                        self.target_securities_codes.add(code)

            logger.info(f"  Loaded {len(codes)} securities codes from code.csv")

            cursor = self.db_conn.cursor()

            # Insert or update companies
            insert_count = 0
            for code in codes:
                cursor.execute("""
                    INSERT INTO edinet.target_companies (securities_code, active)
                    VALUES (%s, TRUE)
                    ON CONFLICT (securities_code) DO UPDATE
                    SET active = TRUE, updated_at = CURRENT_TIMESTAMP
                """, (code,))
                if cursor.rowcount > 0:
                    insert_count += 1

            # Map EDINET codes from edinet_master
            cursor.execute("""
                UPDATE edinet.target_companies tc
                SET edinet_code = em.edinet_code,
                    company_name = em.company_name_jp,
                    updated_at = CURRENT_TIMESTAMP
                FROM public.edinet_master em
                WHERE tc.securities_code = em.securities_code
                AND tc.edinet_code IS NULL
            """)
            mapped_count = cursor.rowcount

            self.db_conn.commit()
            cursor.close()

            logger.info(f"  ✓ Refreshed {insert_count} companies, mapped {mapped_count} EDINET codes")
            return True

        except Exception as e:
            logger.error(f"Error refreshing target companies: {e}")
            return False

    def connect_database(self) -> bool:
        """Connect to PostgreSQL database"""
        try:
            self.db_conn = psycopg2.connect(**DB_CONFIG)
            logger.info("✓ Connected to database")
            return True
        except Exception as e:
            logger.error(f"✗ Database connection failed: {e}")
            return False

    def check_latest_data(self) -> Optional[datetime]:
        """Check the latest data date in database"""
        try:
            cursor = self.db_conn.cursor()
            cursor.execute("""
                SELECT MAX(completed_at)
                FROM edinet.import_log
                WHERE import_status = 'success'
            """)
            result = cursor.fetchone()
            cursor.close()

            if result and result[0]:
                self.latest_db_date = result[0]
                logger.info(f"Latest data in database: {self.latest_db_date.strftime('%Y-%m-%d')}")
                return self.latest_db_date
            else:
                logger.warning("No import history found in database")
                return None

        except Exception as e:
            logger.error(f"Error checking latest data: {e}")
            return None

    def update_edinet_code(self, sec_code: str, edinet_code: str, company_name: str):
        """Update EDINET code in target_companies when discovered from API"""
        try:
            cursor = self.db_conn.cursor()
            cursor.execute("""
                UPDATE edinet.target_companies
                SET edinet_code = %s,
                    company_name = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE securities_code = %s
                AND edinet_code IS NULL
            """, (edinet_code, company_name, sec_code))
            self.db_conn.commit()
            cursor.close()
        except Exception as e:
            logger.warning(f"Failed to update EDINET code for {sec_code}: {e}")

    def is_data_outdated(self) -> bool:
        """Check if database needs updating (data >1 year old)"""
        if not self.latest_db_date:
            logger.info("No existing data - sync needed")
            return True

        age_days = (datetime.now() - self.latest_db_date).days
        logger.info(f"Data age: {age_days} days")

        if age_days > DATA_AGE_THRESHOLD_DAYS:
            logger.info(f"✓ Data is outdated (>{DATA_AGE_THRESHOLD_DAYS} days) - sync needed")
            return True
        else:
            logger.info(f"✓ Data is recent (<{DATA_AGE_THRESHOLD_DAYS} days) - no sync needed")
            return False

    def search_new_reports(self, from_date: Optional[datetime] = None) -> List[Dict]:
        """Search for new reports on EDINET API"""
        if not from_date:
            # Default to 7 days ago if no date provided
            from_date = datetime.now() - timedelta(days=7)

        logger.info(f"Searching EDINET for reports from {from_date.strftime('%Y-%m-%d')}...")

        new_reports = []
        search_date = from_date

        # Search up to today
        while search_date <= datetime.now():
            date_str = search_date.strftime('%Y-%m-%d')

            try:
                # Call EDINET document list API
                url = f"{EDINET_API_BASE}/documents.json"
                params = {
                    'date': date_str,
                    'type': 2,  # Metadata + document list
                    'Subscription-Key': EDINET_API_KEY
                }

                response = requests.get(url, params=params, timeout=30)

                if response.status_code == 200:
                    data = response.json()
                    results = data.get('results', [])

                    # Filter for securities reports (有価証券報告書) AND target companies
                    matched = 0
                    for doc in results:
                        if doc.get('docTypeCode') == '120':  # Securities report
                            sec_code = doc.get('secCode')

                            # Skip if no securities code (e.g., asset management firms)
                            if not sec_code:
                                continue

                            sec_code = sec_code.strip()

                            # Only download if company is in our target list
                            if sec_code and sec_code in self.target_securities_codes:
                                new_reports.append({
                                    'docID': doc.get('docID'),
                                    'edinetCode': doc.get('edinetCode'),
                                    'secCode': sec_code,
                                    'filerName': doc.get('filerName'),
                                    'submitDateTime': doc.get('submitDateTime'),
                                    'date': date_str
                                })
                                matched += 1

                                # Update EDINET code in target_companies if discovered
                                self.update_edinet_code(sec_code, doc.get('edinetCode'), doc.get('filerName'))

                    logger.info(f"  {date_str}: Found {matched} target company reports (from {len(results)} total)")

                elif response.status_code == 404:
                    logger.info(f"  {date_str}: No documents")
                else:
                    logger.warning(f"  {date_str}: API returned status {response.status_code}")

                # Rate limiting - EDINET allows 1 request per second
                time.sleep(1)

            except Exception as e:
                logger.error(f"Error searching {date_str}: {e}")

            search_date += timedelta(days=1)

        logger.info(f"✓ Found {len(new_reports)} new securities reports")
        self.new_reports_count = len(new_reports)
        return new_reports

    def download_report(self, doc_id: str, sec_code: str, edinet_code: str, date: str) -> bool:
        """Download a single report from EDINET"""
        try:
            # Create filename
            filename = f"{sec_code}_{edinet_code}_yuho_{date.replace('-', '')[:7]}.zip"
            filepath = DOWNLOAD_DIR / filename

            # Skip if already downloaded
            if filepath.exists():
                logger.info(f"  ✓ Already exists: {filename}")
                return True

            # Download document
            url = f"{EDINET_API_BASE}/documents/{doc_id}"
            params = {
                'type': 1,  # ZIP file
                'Subscription-Key': EDINET_API_KEY
            }

            response = requests.get(url, params=params, timeout=60)

            if response.status_code == 200:
                filepath.write_bytes(response.content)
                logger.info(f"  ✓ Downloaded: {filename}")
                self.downloaded_count += 1
                return True
            else:
                logger.warning(f"  ✗ Download failed ({response.status_code}): {filename}")
                return False

        except Exception as e:
            logger.error(f"  ✗ Error downloading {doc_id}: {e}")
            return False

    def download_new_reports(self, reports: List[Dict]) -> int:
        """Download multiple reports"""
        logger.info(f"Downloading {min(len(reports), MAX_DOWNLOADS_PER_RUN)} reports...")

        downloaded = 0
        for i, report in enumerate(reports[:MAX_DOWNLOADS_PER_RUN], 1):
            logger.info(f"[{i}/{len(reports)}] {report['filerName']}")

            success = self.download_report(
                report['docID'],
                report.get('secCode', '0000'),
                report['edinetCode'],
                report['date']
            )

            if success:
                downloaded += 1

            # Rate limiting
            time.sleep(1)

        logger.info(f"✓ Downloaded {downloaded} new files")
        return downloaded

    def update_last_download_dates(self):
        """Update last_download_date for all imported companies"""
        try:
            logger.info("Updating last download dates...")
            cursor = self.db_conn.cursor()
            cursor.execute("""
                UPDATE edinet.target_companies tc
                SET last_download_date = subq.last_date,
                    updated_at = CURRENT_TIMESTAMP
                FROM (
                    SELECT
                        company_code,
                        MAX(DATE(completed_at)) as last_date
                    FROM edinet.import_log
                    WHERE import_status = 'success'
                    AND company_code IS NOT NULL
                    GROUP BY company_code
                ) subq
                WHERE tc.edinet_code = subq.company_code
            """)
            updated_count = cursor.rowcount
            self.db_conn.commit()
            cursor.close()
            logger.info(f"✓ Updated {updated_count} company download dates")
        except Exception as e:
            logger.warning(f"Failed to update download dates: {e}")

    def run_import(self) -> bool:
        """Run the incremental import"""
        logger.info("Running incremental import...")

        try:
            import subprocess
            script = BASE_DIR / "claude_2025-10-26_incremental_import.py"

            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logger.info("✓ Import completed successfully")
                # Update last_download_date for imported companies
                self.update_last_download_dates()
                return True
            else:
                logger.error(f"✗ Import failed: {result.stderr}")
                return False

        except Exception as e:
            logger.error(f"✗ Import error: {e}")
            return False

    def run(self) -> bool:
        """Main execution flow"""
        logger.info("=" * 80)
        logger.info("EDINET Daily Sync Started")
        logger.info("=" * 80)
        logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S JST')}")
        logger.info("")

        # Step 1: Connect to database
        if not self.connect_database():
            logger.error("Failed to connect to database - aborting")
            return False

        # Step 2: Refresh target companies from code.csv
        if not self.refresh_target_companies():
            logger.error("Failed to refresh target companies - aborting")
            self.db_conn.close()
            return False

        # Step 3: Check latest data
        self.check_latest_data()

        # Step 4: Determine if sync is needed
        if not self.is_data_outdated():
            logger.info("✓ Database is up to date - no action needed")
            self.db_conn.close()
            return True

        # Step 5: Search for new reports (filtered by target companies)
        search_from = self.latest_db_date if self.latest_db_date else datetime.now() - timedelta(days=7)
        new_reports = self.search_new_reports(search_from)

        if not new_reports:
            logger.info("No new reports found for target companies")
            self.db_conn.close()
            return True

        # Step 6: Download new reports
        self.download_new_reports(new_reports)

        # Step 7: Import to database
        self.run_import()

        # Step 8: Close database connection
        self.db_conn.close()

        # Summary
        logger.info("")
        logger.info("=" * 80)
        logger.info("EDINET Daily Sync Completed")
        logger.info("=" * 80)
        logger.info(f"New reports found: {self.new_reports_count}")
        logger.info(f"Files downloaded: {self.downloaded_count}")
        logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S JST')}")
        logger.info(f"Log file: {log_file}")
        logger.info("=" * 80)

        return True


def main():
    """Entry point"""
    try:
        sync = EDINETDailySync()
        success = sync.run()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
