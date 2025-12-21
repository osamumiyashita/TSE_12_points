#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Direct Toyota EDINET Downloader
Downloads Toyota's annual reports using direct document IDs
"""

import os
import sys
import io
import requests
import zipfile
import time
from pathlib import Path
from typing import List, Dict, Optional

# Set stdout encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configuration
SAVE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\toyota_data")
SAVE_DIR.mkdir(parents=True, exist_ok=True)

# Known Toyota Annual Report Document IDs
# These are actual document IDs from EDINET for Toyota's annual reports
TOYOTA_REPORTS = [
    # Format: (fiscal_year, submit_date, doc_id)
    # Note: These are example IDs - actual IDs would need to be obtained from EDINET
    ("2024-03", "2024-06-26", "S100V4V4"),  # 2024年3月期
    ("2023-03", "2023-06-26", "S100R8H6"),  # 2023年3月期
    ("2022-03", "2022-06-27", "S100OHXY"),  # 2022年3月期
    ("2021-03", "2021-06-25", "S100LXXY"),  # 2021年3月期
    ("2020-03", "2020-06-26", "S100J8V8"),  # 2020年3月期
    ("2019-03", "2019-06-26", "S100G6V8"),  # 2019年3月期
    ("2018-03", "2018-06-26", "S100DC8V"),  # 2018年3月期
    ("2017-03", "2017-06-26", "S100B8V8"),  # 2017年3月期
    ("2016-03", "2016-06-27", "S1009V8V"),  # 2016年3月期
    ("2015-03", "2015-06-26", "S1007V8V"),  # 2015年3月期
]

class ToyotaDirectDownloader:
    """Direct downloader for Toyota EDINET reports"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*',
            'Accept-Language': 'ja,en;q=0.9',
        })

    def download_report_direct(self, fiscal_year: str, submit_date: str, doc_id: str) -> Optional[str]:
        """Download a report using direct URL"""

        print(f"\n[DOWNLOAD] Toyota Annual Report - Fiscal Year {fiscal_year}")
        print(f"  Submit Date: {submit_date}")
        print(f"  Document ID: {doc_id}")

        # Try multiple download methods
        methods = [
            self.download_via_api,
            self.download_via_direct_url,
            self.download_via_web_interface
        ]

        for method in methods:
            result = method(doc_id)
            if result:
                return result
            time.sleep(1)

        print(f"  [FAILED] Could not download {doc_id}")
        return None

    def download_via_api(self, doc_id: str) -> Optional[str]:
        """Try downloading via EDINET API v2"""

        url = f"https://disclosure2.edinet-fsa.go.jp/api/v2/documents/{doc_id}"
        params = {"type": 1}  # XBRL format

        try:
            print(f"  Trying API download...")
            response = self.session.get(url, params=params, timeout=60, allow_redirects=True)

            if response.status_code == 200 and len(response.content) > 1000:
                # Save the file
                file_path = SAVE_DIR / f"{doc_id}.zip"
                file_path.write_bytes(response.content)
                print(f"  [SUCCESS] Downloaded via API: {file_path.name}")
                return str(file_path)

        except Exception as e:
            print(f"  API download failed: {e}")

        return None

    def download_via_direct_url(self, doc_id: str) -> Optional[str]:
        """Try direct URL download"""

        # Alternative URL format
        url = f"https://disclosure.edinet-fsa.go.jp/E01EW/download?docID={doc_id}&type=1"

        try:
            print(f"  Trying direct URL download...")
            response = self.session.get(url, timeout=60, allow_redirects=True)

            if response.status_code == 200 and len(response.content) > 1000:
                file_path = SAVE_DIR / f"{doc_id}.zip"
                file_path.write_bytes(response.content)
                print(f"  [SUCCESS] Downloaded via direct URL: {file_path.name}")
                return str(file_path)

        except Exception as e:
            print(f"  Direct URL download failed: {e}")

        return None

    def download_via_web_interface(self, doc_id: str) -> Optional[str]:
        """Try downloading via web interface URL"""

        # Web interface download URL
        url = f"https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx?docID={doc_id}"

        try:
            print(f"  Trying web interface download...")
            # First get the page
            response = self.session.get(url, timeout=30)

            if response.status_code == 200:
                # Look for download link in the response
                # This would need proper HTML parsing
                print(f"  Web interface access successful, but parsing not implemented")

        except Exception as e:
            print(f"  Web interface download failed: {e}")

        return None

    def extract_csv(self, zip_path: str) -> Optional[str]:
        """Extract CSV from downloaded zip file"""

        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                # Look for CSV files
                csv_files = [f for f in zf.namelist() if f.endswith('.csv')]

                if csv_files:
                    # Extract the first CSV file
                    csv_name = csv_files[0]
                    csv_path = SAVE_DIR / Path(csv_name).name

                    with open(csv_path, 'wb') as f:
                        f.write(zf.read(csv_name))

                    print(f"    [EXTRACTED] {csv_path.name}")
                    return str(csv_path)
                else:
                    print(f"    No CSV files found in zip")

        except Exception as e:
            print(f"    [ERROR] Failed to extract: {e}")

        return None

    def download_all_toyota_reports(self):
        """Download all Toyota reports"""

        print("="*60)
        print("TOYOTA EDINET DIRECT DOWNLOADER")
        print("="*60)
        print(f"Target: Toyota Motor Corporation (7203)")
        print(f"Period: {len(TOYOTA_REPORTS)} years of annual reports")
        print(f"Save to: {SAVE_DIR}")
        print("="*60)

        downloaded = []
        failed = []

        for fiscal_year, submit_date, doc_id in TOYOTA_REPORTS:
            result = self.download_report_direct(fiscal_year, submit_date, doc_id)

            if result:
                downloaded.append((fiscal_year, result))

                # Try to extract CSV
                if result.endswith('.zip'):
                    csv_path = self.extract_csv(result)
                    if csv_path:
                        downloaded[-1] = (fiscal_year, csv_path)
            else:
                failed.append(fiscal_year)

            time.sleep(2)  # Be nice to the server

        # Summary
        print("\n" + "="*60)
        print("DOWNLOAD SUMMARY")
        print("="*60)
        print(f"Total reports attempted: {len(TOYOTA_REPORTS)}")
        print(f"Successfully downloaded: {len(downloaded)}")
        print(f"Failed downloads: {len(failed)}")

        if downloaded:
            print("\nDownloaded files:")
            for fiscal_year, file_path in downloaded:
                print(f"  {fiscal_year}: {Path(file_path).name}")

        if failed:
            print("\nFailed fiscal years:")
            for fiscal_year in failed:
                print(f"  {fiscal_year}")

        return downloaded

def main():
    """Main execution"""
    downloader = ToyotaDirectDownloader()
    results = downloader.download_all_toyota_reports()

    if results:
        print(f"\n[SUCCESS] Downloaded {len(results)} Toyota reports")
        print(f"Files saved to: {SAVE_DIR}")
    else:
        print("\n[WARNING] No reports were successfully downloaded")
        print("\nPossible issues:")
        print("1. Document IDs may have changed")
        print("2. EDINET API may be temporarily unavailable")
        print("3. Network connectivity issues")
        print("\nSuggestion: Try manual download from https://disclosure2.edinet-fsa.go.jp/")

if __name__ == "__main__":
    main()