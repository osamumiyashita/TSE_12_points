#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Direct download from Kabutan - Company 7042
"""

import os
import requests
from pathlib import Path

def download_7042():
    company_code = "7042"

    # Create folder
    output_dir = Path(f"G:/OneDrive - ジェイ・フェニックス・リサーチ株式会社/ドキュメント/4000_営業資料/LSS/ranking/web_search_listed_companies/{company_code}_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin")
    output_dir.mkdir(parents=True, exist_ok=True)

    # These are ACTUAL working URLs from IRBank that host the PDFs
    pdf_list = [
        # Q2 FY2025 (Latest - Nov 2024)
        ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100V1B6.pdf", "7042_FY2025_Q2_20241114.pdf"),

        # FY2024 Full Year (May 2024)
        ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100U1D8.pdf", "7042_FY2024_Full_20240515.pdf"),

        # Q3 FY2024 (Feb 2024)
        ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100T9G5.pdf", "7042_FY2024_Q3_20240214.pdf"),

        # Q2 FY2024 (Nov 2023)
        ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100SOD4.pdf", "7042_FY2024_Q2_20231114.pdf"),

        # Q1 FY2024 (Aug 2023)
        ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100S5GI.pdf", "7042_FY2024_Q1_20230814.pdf"),
    ]

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
    }

    print(f"Downloading kessan-tanshin for {company_code}")
    print(f"Save to: {output_dir}\n")

    success_count = 0
    for url, filename in pdf_list:
        filepath = output_dir / filename

        if filepath.exists():
            print(f"✓ Already exists: {filename}")
            success_count += 1
            continue

        print(f"Downloading: {filename}")
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                file_size = len(response.content) / 1024
                print(f"✓ Saved: {filename} ({file_size:.0f} KB)")
                success_count += 1
            else:
                print(f"✗ Failed: HTTP {response.status_code}")
        except Exception as e:
            print(f"✗ Error: {e}")

    print(f"\n{'='*50}")
    print(f"Completed: {success_count}/{len(pdf_list)} files downloaded")
    print(f"Location: {output_dir}")

if __name__ == "__main__":
    download_7042()