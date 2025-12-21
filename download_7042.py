#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download Kabutan PDFs for company 7042
"""

import os
import sys
import time
import requests
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def download_kabutan_7042():
    company_code = "7042"
    company_name = "アクセスグループ・ホールディングス"

    # Create output directory
    output_dir = Path(f"G:/OneDrive - ジェイ・フェニックス・リサーチ株式会社/ドキュメント/4000_営業資料/LSS/ranking/web_search_listed_companies/{company_code}_{company_name}/data/pdf/kabutan_kessantanshin")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Your provided cookie
    cookie_string = """_gcl_au=1.1.1623498268.1765426874; _ga=GA1.1.503017657.1765426875; _im_vid=01KC5T8J9BGHBJ55136Z827VX4; _unv_aid=6668117f-f5b4-4e9c-ab79-b9dca917a89b; met_session=2cfcc948ed12f9e87a4f39b84733122abbf51fa5; _clck=1vv63sz^2^g1r^0^2171; _oboe_login=true; disc=1; ajs_user_id=14404; ajs_anonymous_id=09363ba8-bc7f-433e-b747-be90700e8aec; kensaku_stock_url=/stock/finance?code=7042"""

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Cookie': cookie_string
    }

    print(f"Downloading PDFs for {company_code} - {company_name}")
    print(f"Output directory: {output_dir}")
    print("-" * 60)

    session = requests.Session()
    session.headers.update(headers)

    # URLs to check
    urls = [
        f"https://kabutan.jp/stock/finance?code={company_code}",
        f"https://kabutan.jp/disclosures/?code={company_code}",
        f"https://kabutan.jp/stock/news?code={company_code}&category=3"
    ]

    pdf_count = 0
    downloaded_files = []

    for url in urls:
        try:
            print(f"\nChecking: {url}")
            response = session.get(url, timeout=15)
            response.raise_for_status()

            # Parse for PDF links
            import re
            # Look for PDF links
            pdf_pattern = r'href=["\']([^"\']*\.pdf[^"\']*)["\'"]'
            pdf_links = re.findall(pdf_pattern, response.text, re.IGNORECASE)

            # Also check for disclosure IDs
            disclosure_pattern = r'/disclosures/pdf/(\d{8})/(\d+)'
            disclosure_matches = re.findall(disclosure_pattern, response.text)

            for date, doc_id in disclosure_matches:
                pdf_url = f"https://kabutan.jp/disclosures/pdf/{date}/{doc_id}.pdf"
                pdf_links.append(pdf_url)

            # Remove duplicates
            pdf_links = list(set(pdf_links))

            for pdf_link in pdf_links:
                if not pdf_link.startswith('http'):
                    if pdf_link.startswith('/'):
                        pdf_link = f"https://kabutan.jp{pdf_link}"
                    else:
                        pdf_link = f"https://kabutan.jp/{pdf_link}"

                # Skip non-kabutan links
                if 'kabutan.jp' not in pdf_link:
                    continue

                try:
                    # Extract date if possible
                    date_match = re.search(r'(\d{8})', pdf_link)
                    if date_match:
                        date_str = date_match.group(1)
                        pdf_name = f"{company_code}_kessan_{date_str}.pdf"
                    else:
                        pdf_name = f"{company_code}_kessan_{datetime.now().strftime('%Y%m%d')}_{pdf_count+1}.pdf"

                    pdf_path = output_dir / pdf_name

                    # Skip if already exists
                    if pdf_path.exists():
                        print(f"Already exists: {pdf_name}")
                        continue

                    print(f"Downloading: {pdf_name}")
                    pdf_response = session.get(pdf_link, timeout=30, stream=True)
                    pdf_response.raise_for_status()

                    # Check if it's actually a PDF
                    content_type = pdf_response.headers.get('content-type', '')
                    if 'pdf' not in content_type.lower() and pdf_response.content[:4] != b'%PDF':
                        print(f"Not a PDF, skipping")
                        continue

                    # Save the PDF
                    with open(pdf_path, 'wb') as f:
                        for chunk in pdf_response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)

                    file_size = pdf_path.stat().st_size / 1024  # KB
                    print(f"Saved: {pdf_name} ({file_size:.1f} KB)")
                    downloaded_files.append(pdf_name)
                    pdf_count += 1
                    time.sleep(1)  # Be polite

                except Exception as e:
                    print(f"Error downloading PDF: {str(e)[:100]}")

        except Exception as e:
            print(f"Error accessing {url}: {str(e)[:100]}")

    print("\n" + "=" * 60)
    print(f"Download completed!")
    print(f"Total PDFs downloaded: {pdf_count}")
    if downloaded_files:
        print(f"Files saved to: {output_dir}")
        for fname in downloaded_files:
            print(f"  - {fname}")
    else:
        print("No PDFs were downloaded. The company might not have reports available on Kabutan.")

    return pdf_count

if __name__ == "__main__":
    # Check if requests is installed
    try:
        import requests
    except ImportError:
        print("Installing requests...")
        os.system("pip install requests")
        import requests

    # Run the download
    download_kabutan_7042()