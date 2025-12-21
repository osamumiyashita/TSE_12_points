#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hybrid EDINET Downloader - API with Web Scraping Fallback
First tries EDINET API, falls back to web scraping if API fails
"""

import os
import sys
import io
import json
import time
import requests
import zipfile
import asyncio
import psycopg2
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor

# Set stdout encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

EDINET_API_BASE = "https://disclosure2.edinet-fsa.go.jp/api/v2"
EDINET_WEB_BASE = "https://disclosure2.edinet-fsa.go.jp"
SAVE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\toyota_downloads")
SAVE_DIR.mkdir(parents=True, exist_ok=True)

class HybridEDINETDownloader:
    """Hybrid downloader with API and web scraping capabilities"""

    def __init__(self):
        self.connection = None
        self.securities_to_edinet = {}
        self.api_available = True
        self.playwright_available = False
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json,text/html,application/xhtml+xml,*/*;q=0.8',
            'Accept-Language': 'ja,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        })

    def connect_db(self) -> bool:
        """Connect to PostgreSQL database"""
        try:
            self.connection = psycopg2.connect(**DB_CONFIG)
            print("[OK] Connected to PostgreSQL database")
            self.load_securities_mapping()
            return True
        except Exception as e:
            print(f"[ERROR] Failed to connect to database: {e}")
            return False

    def load_securities_mapping(self):
        """Load securities code to EDINET code mapping"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT securities_code, edinet_code, company_name
                    FROM companies
                    WHERE securities_code IS NOT NULL
                """)
                for row in cursor.fetchall():
                    if row[0]:
                        self.securities_to_edinet[row[0]] = {
                            'edinet_code': row[1],
                            'company_name': row[2]
                        }
            print(f"[OK] Loaded {len(self.securities_to_edinet)} company mappings")
        except Exception as e:
            print(f"[ERROR] Failed to load mappings: {e}")

    def test_api(self) -> bool:
        """Test if EDINET API is working"""
        try:
            test_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            url = f"{EDINET_API_BASE}/documents.json"
            params = {"date": test_date, "type": 2}

            response = self.session.get(url, params=params, timeout=10, allow_redirects=False)

            # Check if we get JSON response (not redirect)
            if response.status_code == 200:
                data = response.json()
                if data.get("metadata", {}).get("status") == "200":
                    print("[OK] EDINET API is working")
                    return True

            print(f"[WARNING] EDINET API returned status {response.status_code}")
            return False

        except Exception as e:
            print(f"[WARNING] EDINET API test failed: {e}")
            return False

    def search_reports_api(self, edinet_code: str, years: int) -> List[Dict]:
        """Search for reports using EDINET API"""
        print(f"\n[API] Searching for {edinet_code} reports (last {years} years)")
        reports = []

        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * years)

        # Smart search: Check June-July first (most common filing months)
        for year in range(end_date.year, start_date.year - 1, -1):
            found_for_year = False

            # Priority months for annual reports
            priority_months = [6, 7, 5, 8, 4, 9]

            for month in priority_months:
                if found_for_year:
                    break

                for day in [30, 29, 28, 27, 26, 25]:
                    try:
                        date_str = f"{year}-{month:02d}-{day:02d}"
                        url = f"{EDINET_API_BASE}/documents.json"
                        params = {"date": date_str, "type": 2}

                        response = self.session.get(url, params=params, timeout=10)

                        if response.status_code == 200:
                            data = response.json()

                            if data.get("metadata", {}).get("status") == "200":
                                results = data.get("results", [])

                                for doc in results:
                                    if (doc.get("edinetCode") == edinet_code and
                                        doc.get("docTypeCode") == "120"):  # Annual report

                                        report = {
                                            "docID": doc.get("docID"),
                                            "fiscalYear": doc.get("periodEnd"),
                                            "submitDate": date_str,
                                            "docDescription": doc.get("docDescription")
                                        }
                                        reports.append(report)
                                        print(f"  [FOUND] {report['fiscalYear']} - {report['docDescription']}")
                                        found_for_year = True
                                        break

                        time.sleep(0.1)  # Rate limiting

                    except Exception as e:
                        continue

        return reports

    async def search_reports_web(self, securities_code: str, company_name: str, years: int) -> List[Dict]:
        """Search for reports using web scraping (fallback)"""
        print(f"\n[WEB] Searching via web scraping for {company_name} ({securities_code})")

        try:
            from playwright.async_api import async_playwright
            self.playwright_available = True
        except ImportError:
            print("[ERROR] Playwright not installed. Installing...")
            os.system("pip install playwright")
            os.system("playwright install chromium")
            from playwright.async_api import async_playwright

        reports = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(accept_downloads=True)
            page = await context.new_page()

            try:
                # Navigate to EDINET search page
                await page.goto(f"{EDINET_WEB_BASE}/WEEK0010.aspx")
                await page.wait_for_load_state("networkidle")

                # Enter securities code
                code_input = await page.query_selector('input[id*="TextBox_Sec"]')
                if code_input:
                    await code_input.fill(securities_code)
                    await page.wait_for_timeout(500)

                # Set date range for search
                end_date = datetime.now()
                start_date = end_date - timedelta(days=365 * years)

                # Set start date
                start_input = await page.query_selector('input[id*="cal_base_from"]')
                if start_input:
                    await start_input.fill(start_date.strftime("%Y/%m/%d"))

                # Set end date
                end_input = await page.query_selector('input[id*="cal_base_to"]')
                if end_input:
                    await end_input.fill(end_date.strftime("%Y/%m/%d"))

                # Click search button
                search_btn = await page.query_selector('input[type="submit"][value*="検索"]')
                if search_btn:
                    await search_btn.click()
                    await page.wait_for_load_state("networkidle")
                    await page.wait_for_timeout(2000)

                # Parse results
                rows = await page.query_selector_all('table[id*="Grid"] tr')

                for row in rows[1:]:  # Skip header
                    cells = await row.query_selector_all('td')
                    if len(cells) >= 5:
                        doc_type = await cells[2].inner_text()

                        if "有価証券報告書" in doc_type:
                            # Extract document info
                            submit_date = await cells[0].inner_text()
                            doc_title = await cells[1].inner_text()

                            # Find download link
                            link = await cells[4].query_selector('a')
                            if link:
                                href = await link.get_attribute('href')
                                doc_id = self.extract_doc_id(href)

                                report = {
                                    "docID": doc_id,
                                    "submitDate": submit_date,
                                    "docDescription": doc_title,
                                    "fiscalYear": self.extract_fiscal_year(doc_title)
                                }
                                reports.append(report)
                                print(f"  [FOUND] {report['fiscalYear']} - {doc_title}")

            except Exception as e:
                print(f"[ERROR] Web scraping failed: {e}")

            finally:
                await browser.close()

        return reports

    def extract_doc_id(self, href: str) -> str:
        """Extract document ID from URL"""
        if "docID=" in href:
            return href.split("docID=")[1].split("&")[0]
        return ""

    def extract_fiscal_year(self, title: str) -> str:
        """Extract fiscal year from document title"""
        import re
        # Look for pattern like "2024年3月期"
        match = re.search(r'(\d{4})年(\d{1,2})月期', title)
        if match:
            return f"{match.group(1)}-{match.group(2).zfill(2)}"
        return ""

    def download_report(self, doc_id: str, output_dir: Path) -> Optional[str]:
        """Download report (XBRL/CSV) from EDINET"""
        if not doc_id:
            return None

        print(f"  Downloading {doc_id}...")

        # Try API download first
        url = f"{EDINET_API_BASE}/documents/{doc_id}"
        params = {"type": 1}  # XBRL format

        try:
            response = self.session.get(url, params=params, timeout=60)

            if response.status_code == 200:
                # Save zip file
                zip_path = output_dir / f"{doc_id}.zip"
                zip_path.write_bytes(response.content)

                # Extract CSV if available
                with zipfile.ZipFile(zip_path, 'r') as zf:
                    for file in zf.namelist():
                        if file.endswith('.csv'):
                            csv_path = output_dir / Path(file).name
                            with open(csv_path, 'wb') as f:
                                f.write(zf.read(file))
                            print(f"    [OK] Saved CSV: {csv_path.name}")
                            zip_path.unlink()  # Remove zip after extraction
                            return str(csv_path)

                print(f"    [OK] Saved ZIP: {zip_path.name}")
                return str(zip_path)

        except Exception as e:
            print(f"    [ERROR] Download failed: {e}")

        return None

    async def download_toyota(self, years: int = 10):
        """Main function to download Toyota data"""
        print("\n" + "="*60)
        print("HYBRID EDINET DOWNLOADER - TOYOTA")
        print("="*60)

        # Get Toyota info from database
        toyota_info = self.securities_to_edinet.get("7203")

        if not toyota_info:
            print("[ERROR] Toyota not found in database. Please add it first.")
            return

        edinet_code = toyota_info['edinet_code']
        company_name = toyota_info['company_name']

        print(f"Company: {company_name}")
        print(f"Securities Code: 7203")
        print(f"EDINET Code: {edinet_code}")
        print(f"Period: Last {years} years")

        # Step 1: Test API availability
        self.api_available = self.test_api()

        reports = []

        # Step 2: Try API first
        if self.api_available:
            reports = self.search_reports_api(edinet_code, years)

        # Step 3: Fall back to web scraping if needed
        if not reports:
            print("\n[INFO] API didn't return results. Trying web scraping...")
            reports = await self.search_reports_web("7203", company_name, years)

        # Step 4: Download reports
        if reports:
            print(f"\n[INFO] Found {len(reports)} reports. Starting download...")

            success_count = 0
            for report in reports:
                result = self.download_report(report['docID'], SAVE_DIR)
                if result:
                    success_count += 1

                    # Import to database
                    self.import_to_database(result, report)

            print(f"\n[COMPLETE] Downloaded {success_count}/{len(reports)} reports")
        else:
            print("\n[WARNING] No reports found")

    def import_to_database(self, file_path: str, report_info: Dict):
        """Import downloaded file to PostgreSQL"""
        try:
            if file_path.endswith('.csv'):
                # Import CSV to database
                df = pd.read_csv(file_path, encoding='utf-16', sep='\t')

                # Here you would process and insert the data
                # This is simplified - you'd need actual table schema
                print(f"    [DB] Would import {len(df)} rows from {Path(file_path).name}")

        except Exception as e:
            print(f"    [DB ERROR] Failed to import: {e}")

async def main():
    """Main execution function"""
    downloader = HybridEDINETDownloader()

    if not downloader.connect_db():
        print("[ERROR] Cannot proceed without database connection")
        return

    try:
        # Download Toyota data for 10 years
        await downloader.download_toyota(years=10)

    finally:
        if downloader.connection:
            downloader.connection.close()
            print("\n[OK] Database connection closed")

if __name__ == "__main__":
    # Run the async main function
    if sys.platform == "win32":
        # Use ProactorEventLoop for Windows with subprocesses
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(main())
        finally:
            loop.close()
    else:
        asyncio.run(main())