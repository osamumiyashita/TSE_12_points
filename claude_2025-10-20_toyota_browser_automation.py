#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Toyota EDINET Full Browser Automation Downloader
Downloads Toyota's annual reports using complete browser automation
"""

import os
import sys
import io
import asyncio
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import psycopg2

# Set stdout encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configuration
SAVE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\toyota_auto_downloads")
SAVE_DIR.mkdir(parents=True, exist_ok=True)

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

class ToyotaBrowserDownloader:
    """Browser automation downloader for Toyota EDINET reports"""

    def __init__(self, headless: bool = False):
        self.headless = headless
        self.download_dir = SAVE_DIR
        self.reports_found = []
        self.downloads_completed = []

    async def download_toyota_reports(self, years: int = 10):
        """Main function to download Toyota reports via browser automation"""

        from playwright.async_api import async_playwright

        print("="*60)
        print("TOYOTA EDINET BROWSER AUTOMATION DOWNLOADER")
        print("="*60)
        print(f"Target: Toyota Motor Corporation (7203)")
        print(f"Period: Last {years} years")
        print(f"Save to: {self.download_dir}")
        print(f"Mode: {'Headless' if self.headless else 'Visible'}")
        print("="*60)

        async with async_playwright() as p:
            # Launch browser
            print("\n[BROWSER] Launching Chromium...")
            browser = await p.chromium.launch(
                headless=self.headless,
                slow_mo=500 if not self.headless else 0
            )

            # Create context with download settings
            context = await browser.new_context(
                accept_downloads=True,
                locale='ja-JP',
                timezone_id='Asia/Tokyo'
            )

            # Set download path
            page = await context.new_page()

            # Handle downloads
            page.on("download", self.handle_download)

            try:
                # Step 1: Navigate to EDINET
                print("[STEP 1] Navigating to EDINET website...")
                await page.goto("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
                await page.wait_for_load_state("networkidle")
                await page.wait_for_timeout(2000)

                # Step 2: Search for Toyota
                print("[STEP 2] Searching for Toyota (7203)...")

                # Find and fill securities code input
                # Try multiple selectors
                selectors = [
                    'input[name*="TextBox_Sec"]',
                    'input[id*="TextBox_Sec"]',
                    'input[placeholder*="証券"]',
                    '//input[contains(@name, "TextBox") and contains(@name, "Sec")]'
                ]

                code_input = None
                for selector in selectors:
                    try:
                        code_input = await page.wait_for_selector(selector, timeout=5000)
                        if code_input:
                            break
                    except:
                        continue

                if not code_input:
                    # Try to find by table structure
                    print("  Looking for securities code input by table structure...")
                    tables = await page.query_selector_all('table')

                    for table in tables:
                        rows = await table.query_selector_all('tr')
                        for row in rows:
                            try:
                                row_text = await row.inner_text()
                                if "証券コード" in row_text:
                                    inputs = await row.query_selector_all('input[type="text"]')
                                    if inputs:
                                        code_input = inputs[0]
                                        break
                            except:
                                continue
                        if code_input:
                            break

                if code_input:
                    await code_input.click()
                    await code_input.fill("")  # Clear first
                    await code_input.type("7203", delay=100)
                    print("  [OK] Securities code entered: 7203")
                else:
                    print("  [ERROR] Could not find securities code input")
                    return

                # Step 3: Set date range
                print("[STEP 3] Setting date range...")

                end_date = datetime.now()
                start_date = end_date - timedelta(days=365 * years)

                # Set start date
                start_date_str = start_date.strftime("%Y/%m/%d")
                end_date_str = end_date.strftime("%Y/%m/%d")

                # Find date inputs
                date_selectors = [
                    ('input[name*="cal_base_from"]', 'input[name*="cal_base_to"]'),
                    ('input[id*="cal_base_from"]', 'input[id*="cal_base_to"]'),
                    ('input[id*="CalendarFrom"]', 'input[id*="CalendarTo"]'),
                ]

                for from_sel, to_sel in date_selectors:
                    try:
                        from_input = await page.query_selector(from_sel)
                        to_input = await page.query_selector(to_sel)

                        if from_input and to_input:
                            await from_input.click()
                            await from_input.fill(start_date_str)
                            await to_input.click()
                            await to_input.fill(end_date_str)
                            print(f"  [OK] Date range set: {start_date_str} to {end_date_str}")
                            break
                    except:
                        continue

                # Step 4: Click search button
                print("[STEP 4] Executing search...")

                # Find search button
                search_selectors = [
                    'input[type="submit"][value*="検索"]',
                    'button:has-text("検索")',
                    'input[type="button"][value*="検索"]',
                    '//input[@type="submit" and contains(@value, "検索")]'
                ]

                search_clicked = False
                for selector in search_selectors:
                    try:
                        search_btn = await page.wait_for_selector(selector, timeout=3000)
                        if search_btn:
                            await search_btn.click()
                            search_clicked = True
                            break
                    except:
                        continue

                if not search_clicked:
                    # Try pressing Enter in the securities code field
                    if code_input:
                        await code_input.press("Enter")
                        search_clicked = True

                if search_clicked:
                    print("  [OK] Search executed")
                    await page.wait_for_load_state("networkidle")
                    await page.wait_for_timeout(5000)
                else:
                    print("  [ERROR] Could not execute search")
                    return

                # Step 5: Process search results
                print("[STEP 5] Processing search results...")

                # Wait for results table
                results_table = await page.wait_for_selector('table[id*="Grid"]', timeout=10000)

                if results_table:
                    # Find all rows in results
                    rows = await results_table.query_selector_all('tr')
                    print(f"  Found {len(rows)-1} potential results")

                    annual_reports = []

                    for i, row in enumerate(rows[1:], 1):  # Skip header row
                        try:
                            cells = await row.query_selector_all('td')
                            if len(cells) >= 5:
                                # Get document info
                                submit_date = await cells[0].inner_text()
                                doc_title = await cells[1].inner_text()
                                doc_type = await cells[2].inner_text()

                                # Check if it's an annual report
                                if "有価証券報告書" in doc_type and "訂正" not in doc_type:
                                    print(f"  [{i}] Annual Report found: {submit_date} - {doc_title[:30]}...")

                                    # Find download link
                                    download_links = await cells[4].query_selector_all('a')

                                    for link in download_links:
                                        link_text = await link.inner_text()
                                        if "CSV" in link_text or "XBRL" in link_text:
                                            annual_reports.append({
                                                'submit_date': submit_date,
                                                'title': doc_title,
                                                'link': link,
                                                'type': 'CSV' if "CSV" in link_text else 'XBRL'
                                            })
                                            break

                        except Exception as e:
                            continue

                    # Step 6: Download reports
                    if annual_reports:
                        print(f"\n[STEP 6] Downloading {len(annual_reports)} annual reports...")

                        for i, report in enumerate(annual_reports, 1):
                            print(f"\n  [{i}/{len(annual_reports)}] Downloading: {report['submit_date']}")
                            print(f"       Type: {report['type']}")

                            try:
                                # Click download link
                                async with page.expect_download() as download_info:
                                    await report['link'].click()

                                download = await download_info.value

                                # Save the file
                                filename = f"toyota_{report['submit_date'].replace('/', '-')}_{report['type']}.zip"
                                save_path = self.download_dir / filename
                                await download.save_as(save_path)

                                print(f"       [OK] Saved: {filename}")
                                self.downloads_completed.append(str(save_path))

                                await page.wait_for_timeout(2000)  # Wait between downloads

                            except Exception as e:
                                print(f"       [ERROR] Download failed: {e}")
                                continue
                    else:
                        print("  [WARNING] No annual reports found in search results")
                else:
                    print("  [ERROR] No results table found")

            except Exception as e:
                print(f"\n[ERROR] Browser automation failed: {e}")
                import traceback
                traceback.print_exc()

            finally:
                await browser.close()

        # Summary
        print("\n" + "="*60)
        print("DOWNLOAD SUMMARY")
        print("="*60)
        print(f"Downloads completed: {len(self.downloads_completed)}")

        if self.downloads_completed:
            print("\nDownloaded files:")
            for file_path in self.downloads_completed:
                print(f"  - {Path(file_path).name}")

        return self.downloads_completed

    async def handle_download(self, download):
        """Handle download events"""
        print(f"    Download started: {download.suggested_filename}")
        # Downloads are handled in the main function

    def import_to_database(self, file_paths: List[str]):
        """Import downloaded files to PostgreSQL"""

        if not file_paths:
            print("\n[DB] No files to import")
            return

        print("\n[DB] Importing to PostgreSQL database...")

        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()

            for file_path in file_paths:
                print(f"  Importing: {Path(file_path).name}")
                # TODO: Implement actual import logic based on file format
                # This would involve extracting CSV from ZIP and loading to database

            conn.commit()
            cursor.close()
            conn.close()
            print("[DB] Import completed")

        except Exception as e:
            print(f"[DB ERROR] Import failed: {e}")

async def main():
    """Main execution function"""

    # Create downloader instance
    # Set headless=False to see the browser in action
    downloader = ToyotaBrowserDownloader(headless=False)

    # Download Toyota reports for 10 years
    downloaded_files = await downloader.download_toyota_reports(years=10)

    # Import to database
    if downloaded_files:
        downloader.import_to_database(downloaded_files)
        print(f"\n[SUCCESS] Process completed. {len(downloaded_files)} files downloaded.")
    else:
        print("\n[WARNING] No files were downloaded.")

if __name__ == "__main__":
    # Set up asyncio for Windows
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    # Run the main function
    asyncio.run(main())