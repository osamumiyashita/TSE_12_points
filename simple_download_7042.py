#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SIMPLE Kabutan Downloader - No Selenium, just direct download!
"""

import os
import time
import requests
from pathlib import Path

def simple_download():
    company_code = "7042"

    # Create output folder
    output_dir = Path(f"G:/OneDrive - ジェイ・フェニックス・リサーチ株式会社/ドキュメント/4000_営業資料/LSS/ranking/web_search_listed_companies/{company_code}_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin")
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Downloading for {company_code}")
    print(f"Save to: {output_dir}")

    # Direct PDF URLs from Kabutan (these are common patterns)
    # You need to get these URLs by right-clicking "Save as" on Kabutan website
    pdf_urls = [
        # Latest kessan tanshin - you need to update these URLs
        # Example format:
        f"https://kabutan.jp/disclosures/pdf/20241114/140120241113522498/140120241113522498.pdf",
        f"https://kabutan.jp/disclosures/pdf/20240814/140120240813571042/140120240813571042.pdf",
        f"https://kabutan.jp/disclosures/pdf/20240515/140120240515598101/140120240515598101.pdf",
        f"https://kabutan.jp/disclosures/pdf/20240214/140120240213535211/140120240213535211.pdf",
    ]

    # Simple headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
    }

    for url in pdf_urls:
        try:
            # Extract date from URL
            date_part = url.split('/')[5]  # Gets the date like "20241114"
            filename = f"{company_code}_kessan_{date_part}.pdf"
            filepath = output_dir / filename

            if filepath.exists():
                print(f"Skip (exists): {filename}")
                continue

            print(f"Downloading: {filename}")
            response = requests.get(url, headers=headers, timeout=30)

            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                print(f"✓ Saved: {filename}")
            else:
                print(f"✗ Failed: {response.status_code}")

            time.sleep(1)

        except Exception as e:
            print(f"Error: {e}")

    print("\nDone!")

if __name__ == "__main__":
    simple_download()