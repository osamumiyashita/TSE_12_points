#!/usr/bin/env python3
"""
Simple Kabutan PDF Downloader - Just click and download!
"""

import os
import time
import requests
from pathlib import Path
from datetime import datetime

def download_kabutan_simple(company_code):
    """
    Super simple downloader - just provide company code!

    Args:
        company_code: 4-digit company code (e.g., "9252", "7042", etc.)
    """

    # Create output directory
    output_dir = Path(f"G:/OneDrive - ジェイ・フェニックス・リサーチ株式会社/ドキュメント/4000_営業資料/LSS/ranking/web_search_listed_companies/{company_code}/data/pdf/kabutan_kessantanshin")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Simple cookie string - minimal required
    cookie_string = '_oboe_login=true; disc=1; ajs_user_id=14404'

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
        'Cookie': cookie_string
    }

    print(f"\n🔍 Searching for {company_code} PDFs...")
    print(f"📁 Save to: {output_dir}\n")

    # Kabutan URLs to check
    urls_to_check = [
        f"https://kabutan.jp/stock/finance?code={company_code}",
        f"https://kabutan.jp/disclosures/?code={company_code}",
        f"https://kabutan.jp/stock/news?code={company_code}&category=3"  # Category 3 = kessan
    ]

    session = requests.Session()
    session.headers.update(headers)

    pdf_count = 0

    for url in urls_to_check:
        try:
            print(f"Checking: {url}")
            response = session.get(url, timeout=10)

            # Find PDF links in page
            if 'pdf' in response.text.lower():
                # Quick and dirty PDF extraction
                import re
                pdf_pattern = r'href="([^"]*\.pdf[^"]*)"'
                pdf_links = re.findall(pdf_pattern, response.text, re.IGNORECASE)

                for pdf_link in pdf_links:
                    if not pdf_link.startswith('http'):
                        pdf_link = f"https://kabutan.jp{pdf_link}"

                    # Download PDF
                    try:
                        pdf_name = f"{company_code}_kessan_{datetime.now().strftime('%Y%m%d')}_{pdf_count+1}.pdf"
                        pdf_path = output_dir / pdf_name

                        print(f"📥 Downloading: {pdf_name}")
                        pdf_data = session.get(pdf_link, timeout=30).content

                        with open(pdf_path, 'wb') as f:
                            f.write(pdf_data)

                        print(f"✅ Saved: {pdf_name}")
                        pdf_count += 1
                        time.sleep(1)

                    except Exception as e:
                        print(f"❌ Skip: {e}")

        except Exception as e:
            print(f"⚠️ Error checking {url}: {e}")

    print(f"\n{'='*50}")
    print(f"✨ Done! Downloaded {pdf_count} PDFs")
    print(f"📂 Location: {output_dir}")

    return pdf_count

# MAIN - Just change the company code here!
if __name__ == "__main__":
    # 👇 CHANGE THIS NUMBER TO YOUR COMPANY CODE
    COMPANY_CODE = "####"  # <- Replace #### with your code (e.g., "9252")

    if COMPANY_CODE == "####":
        print("\n⚠️  Please edit this file and replace #### with your company code!")
        print("   Example: COMPANY_CODE = '9252'")
        company = input("\nOr enter company code now: ")
        if company:
            download_kabutan_simple(company)
    else:
        download_kabutan_simple(COMPANY_CODE)