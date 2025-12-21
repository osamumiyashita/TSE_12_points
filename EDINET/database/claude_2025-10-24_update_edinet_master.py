#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Master Data Updater
EDINETコードリストを定期的にダウンロードして edinet_master を更新

Purpose:
- Download latest EDINET code list from official API
- Update edinet_master table with new/changed data
- History is automatically tracked via trigger

Usage:
- Run manually: python claude_2025-10-24_update_edinet_master.py
- Schedule daily: Add to cron/Task Scheduler

Created: 2025-10-24
"""

import os
import sys
import io
import requests
import psycopg2
from datetime import datetime, date
from pathlib import Path
import zipfile
import csv
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

# Load environment
load_dotenv()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configuration
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "edinet"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "SecurePassword123!")
}

EDINET_CODE_LIST_PAGE = "https://disclosure2.edinet-fsa.go.jp/weee0010.aspx"

CACHE_DIR = Path(__file__).parent / "cache" / "code_lists"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def download_edinet_code_list():
    """Download EDINET code list CSV file using Selenium (100% automated)"""
    print("Downloading EDINET code list from web using browser automation...")

    driver = None
    try:
        # Setup Chrome options
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # Run in background - DISABLED for testing
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        # chrome_options.add_argument('--disable-gpu')

        # Set download directory
        download_dir = str(CACHE_DIR.absolute())
        prefs = {
            "download.default_directory": download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        print("  Starting browser...")
        # Initialize driver (will use chromedriver in PATH)
        driver = webdriver.Chrome(options=chrome_options)

        # Navigate to page
        print("  Accessing EDINET code list page...")
        driver.get(EDINET_CODE_LIST_PAGE)

        # Wait for page to load completely
        time.sleep(5)  # Give ASP.NET time to render

        # Try to find the button
        print("  Looking for download button...")
        try:
            # Try by ID first
            download_button = driver.find_element(By.ID, "BTNDOWNLOADEDINET")
        except:
            # Try by name as fallback
            download_button = driver.find_element(By.NAME, "BTNDOWNLOADEDINET")

        if not download_button:
            print("  Error: Could not find download button")
            # Save screenshot for debugging
            driver.save_screenshot(str(CACHE_DIR / "error_screenshot.png"))
            return None

        # Click download button
        print("  Clicking download button...")
        driver.execute_script("arguments[0].click();", download_button)  # JavaScript click
        time.sleep(2)  # Wait for download to start

        # Wait for download to complete (check for new file in download directory)
        print("  Waiting for download to complete...")
        timeout = 60  # 60 seconds timeout
        start_time = time.time()

        # Check both our cache directory and user's Downloads folder
        downloads_dir = Path.home() / "Downloads"

        # Get list of files before download (looking for both ZIP and CSV, including numbered copies)
        existing_cache = set(CACHE_DIR.glob("*.zip")) | set(CACHE_DIR.glob("*.csv"))
        existing_downloads = set(downloads_dir.glob("Edinetcode*.zip")) | set(downloads_dir.glob("Edinetcode*.csv"))

        while time.time() - start_time < timeout:
            time.sleep(2)

            # Check cache directory (all files to catch "Edinetcode_20251024 (1).zip" patterns)
            current_cache = set(CACHE_DIR.glob("*.zip")) | set(CACHE_DIR.glob("*.csv"))
            new_in_cache = current_cache - existing_cache

            # Check Downloads directory
            current_downloads = set(downloads_dir.glob("Edinetcode*.zip")) | set(downloads_dir.glob("Edinetcode*.csv"))
            new_in_downloads = current_downloads - existing_downloads

            new_files = new_in_cache or new_in_downloads

            # Debug output
            if int(time.time() - start_time) % 10 == 0:
                print(f"  [Debug] Waiting... ({int(time.time() - start_time)}s elapsed)")

            if new_files:
                # Download complete - get the file (could be in either location)
                downloaded_file = list(new_in_cache)[0] if new_in_cache else list(new_in_downloads)[0]
                print(f"  ✓ Downloaded: {downloaded_file.name} ({downloaded_file.stat().st_size:,} bytes)")

                # If downloaded to Downloads folder, move to cache
                if downloaded_file.parent == downloads_dir:
                    target_path = CACHE_DIR / downloaded_file.name
                    downloaded_file.rename(target_path)
                    downloaded_file = target_path
                    print(f"  Moved to cache directory")

                # If it's a ZIP file, extract it
                if downloaded_file.suffix == '.zip':
                    print("  Extracting ZIP file...")
                    extract_dir = CACHE_DIR / "extracted"
                    extract_dir.mkdir(exist_ok=True)

                    with zipfile.ZipFile(downloaded_file, 'r') as zf:
                        zf.extractall(extract_dir)

                    # Find the CSV file
                    csv_files = list(extract_dir.glob("*.csv"))
                    if not csv_files:
                        print("  Error: No CSV found in ZIP")
                        return None

                    csv_path = csv_files[0]

                    # Rename and move to code_lists directory
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    new_path = CACHE_DIR / f"EdinetcodeList_{timestamp}.csv"
                    csv_path.rename(new_path)

                    file_size = new_path.stat().st_size
                    print(f"  ✓ Extracted CSV: {new_path.name} ({file_size:,} bytes)")

                    return new_path
                else:
                    # Already CSV, just rename
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    new_path = CACHE_DIR / f"EdinetcodeList_{timestamp}.csv"
                    downloaded_file.rename(new_path)
                    return new_path

        print("  Error: Download timeout")
        return None

    except Exception as e:
        print(f"  Error downloading: {e}")
        import traceback
        traceback.print_exc()
        return None

    finally:
        if driver:
            driver.quit()

def parse_csv(csv_path: Path):
    """Parse CSV file"""
    print(f"Parsing CSV: {csv_path.name}")

    try:
        # Parse CSV with different encodings
        companies = []
        encodings = ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig']

        for encoding in encodings:
            try:
                with open(csv_path, 'r', encoding=encoding) as f:
                    # Skip first line (metadata row)
                    f.readline()

                    reader = csv.DictReader(f)

                    for row in reader:
                        # CSV uses full-width "EDINET" in header
                        edinet_code = row.get('EDINETコード', row.get('ＥＤＩＮＥＴコード', '')).strip()
                        if not edinet_code:
                            continue

                        company = {
                            'edinet_code': edinet_code,
                            'submitter_type': row.get('提出者種別', '').strip(),
                            'listing_status': row.get('上場区分', '').strip(),
                            'consolidation_flag': row.get('連結の有無', '').strip(),
                            'capital_amount': _parse_int(row.get('資本金', '')),
                            'fiscal_year_end': row.get('決算日', '').strip(),
                            'company_name_jp': row.get('提出者名', '').strip(),
                            'company_name_en': row.get('提出者名（英字）', '').strip(),
                            'company_name_kana': row.get('提出者名（ヨミ）', '').strip(),
                            'address': row.get('所在地', '').strip(),
                            'industry_type': row.get('提出者業種', '').strip(),
                            'securities_code': row.get('証券コード', '').strip() or None,
                            'corporate_number': row.get('提出者法人番号', '').strip() or None
                        }
                        companies.append(company)

                print(f"  ✓ Parsed {len(companies)} companies (encoding: {encoding})")
                return companies

            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"  Error with encoding {encoding}: {e}")
                continue

        print("  Error: Could not parse CSV with any encoding")
        return []

    except Exception as e:
        print(f"  Error extracting/parsing: {e}")
        return []

def _parse_int(value):
    """Parse integer from string"""
    if not value:
        return None
    try:
        return int(value.replace(',', '').strip())
    except:
        return None

def update_database(conn, companies):
    """Update edinet_master with new data (history tracked automatically)"""
    print(f"\nUpdating database with {len(companies)} companies...")

    stats = {
        'inserted': 0,
        'updated': 0,
        'unchanged': 0,
        'errors': 0
    }

    try:
        with conn.cursor() as cursor:
            today = date.today()

            for company in companies:
                try:
                    cursor.execute("""
                        INSERT INTO edinet_master (
                            edinet_code, submitter_type, listing_status, consolidation_flag,
                            capital_amount, fiscal_year_end, company_name_jp, company_name_en,
                            company_name_kana, address, industry_type, securities_code,
                            corporate_number, download_date, updated_at
                        ) VALUES (
                            %(edinet_code)s, %(submitter_type)s, %(listing_status)s, %(consolidation_flag)s,
                            %(capital_amount)s, %(fiscal_year_end)s, %(company_name_jp)s, %(company_name_en)s,
                            %(company_name_kana)s, %(address)s, %(industry_type)s, %(securities_code)s,
                            %(corporate_number)s, %(download_date)s, CURRENT_TIMESTAMP
                        )
                        ON CONFLICT (edinet_code) DO UPDATE SET
                            submitter_type = EXCLUDED.submitter_type,
                            listing_status = EXCLUDED.listing_status,
                            consolidation_flag = EXCLUDED.consolidation_flag,
                            capital_amount = EXCLUDED.capital_amount,
                            fiscal_year_end = EXCLUDED.fiscal_year_end,
                            company_name_jp = EXCLUDED.company_name_jp,
                            company_name_en = EXCLUDED.company_name_en,
                            company_name_kana = EXCLUDED.company_name_kana,
                            address = EXCLUDED.address,
                            industry_type = EXCLUDED.industry_type,
                            securities_code = EXCLUDED.securities_code,
                            corporate_number = EXCLUDED.corporate_number,
                            download_date = EXCLUDED.download_date,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE edinet_master.submitter_type IS DISTINCT FROM EXCLUDED.submitter_type
                           OR edinet_master.listing_status IS DISTINCT FROM EXCLUDED.listing_status
                           OR edinet_master.consolidation_flag IS DISTINCT FROM EXCLUDED.consolidation_flag
                           OR edinet_master.capital_amount IS DISTINCT FROM EXCLUDED.capital_amount
                           OR edinet_master.fiscal_year_end IS DISTINCT FROM EXCLUDED.fiscal_year_end
                           OR edinet_master.company_name_jp IS DISTINCT FROM EXCLUDED.company_name_jp
                           OR edinet_master.company_name_en IS DISTINCT FROM EXCLUDED.company_name_en
                           OR edinet_master.company_name_kana IS DISTINCT FROM EXCLUDED.company_name_kana
                           OR edinet_master.address IS DISTINCT FROM EXCLUDED.address
                           OR edinet_master.industry_type IS DISTINCT FROM EXCLUDED.industry_type
                           OR edinet_master.securities_code IS DISTINCT FROM EXCLUDED.securities_code
                           OR edinet_master.corporate_number IS DISTINCT FROM EXCLUDED.corporate_number
                        RETURNING (xmax = 0) AS inserted
                    """, {**company, 'download_date': today})

                    result = cursor.fetchone()
                    if result:
                        if result[0]:  # xmax = 0 means INSERT
                            stats['inserted'] += 1
                        else:  # xmax != 0 means UPDATE
                            stats['updated'] += 1
                    else:
                        stats['unchanged'] += 1

                except Exception as e:
                    stats['errors'] += 1
                    print(f"  Error processing {company.get('edinet_code')}: {e}")

            conn.commit()

        print(f"\n✓ Database update completed:")
        print(f"  - Inserted: {stats['inserted']}")
        print(f"  - Updated: {stats['updated']}")
        print(f"  - Unchanged: {stats['unchanged']}")
        print(f"  - Errors: {stats['errors']}")

        return stats

    except Exception as e:
        print(f"Error updating database: {e}")
        conn.rollback()
        return stats

def show_summary(conn):
    """Show summary statistics"""
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    with conn.cursor() as cursor:
        # Current data
        cursor.execute("SELECT COUNT(*) FROM edinet_master")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM v_current_listed_companies")
        listed = cursor.fetchone()[0]

        # History data
        cursor.execute("SELECT COUNT(*) FROM edinet_master_history")
        history_total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM edinet_master_history WHERE is_current = TRUE")
        history_current = cursor.fetchone()[0]

        # Recent changes
        cursor.execute("""
            SELECT change_type, COUNT(*)
            FROM edinet_master_history
            WHERE effective_from > CURRENT_TIMESTAMP - INTERVAL '1 day'
            GROUP BY change_type
        """)
        recent_changes = cursor.fetchall()

    print(f"\nCurrent Data:")
    print(f"  Total companies: {total:,}")
    print(f"  Listed companies: {listed:,}")

    print(f"\nHistory Data:")
    print(f"  Total history records: {history_total:,}")
    print(f"  Current records: {history_current:,}")
    print(f"  Historical records: {history_total - history_current:,}")

    if recent_changes:
        print(f"\nRecent Changes (last 24 hours):")
        for change_type, count in recent_changes:
            print(f"  {change_type}: {count}")

def main():
    """Main execution"""
    print("=" * 80)
    print("EDINET Master Data Updater (100% Automated)")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Download CSV from web
    csv_path = download_edinet_code_list()
    if not csv_path:
        print("\nFailed to download EDINET code list")
        return

    # Parse
    companies = parse_csv(csv_path)
    if not companies:
        print("\nFailed to parse companies data")
        return

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"\n✓ Connected to database: {DB_CONFIG['database']}")
    except Exception as e:
        print(f"\nDatabase connection failed: {e}")
        return

    try:
        # Update
        stats = update_database(conn, companies)

        # Summary
        show_summary(conn)

        print(f"\n✓ Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
