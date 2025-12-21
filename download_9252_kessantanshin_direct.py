#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download Kessan-Tanshin PDFs for Company 9252 (ラストワンマイル)
Downloads all 決算短信 from Kabutan using direct download method
"""

import requests
from bs4 import BeautifulSoup
import os
import time
import re
from urllib.parse import urljoin
from datetime import datetime

def clean_filename(text):
    """Create safe filename from text"""
    # Remove invalid characters
    safe = re.sub(r'[<>:"/\\|?*]', '_', text)
    # Remove extra spaces
    safe = re.sub(r'\s+', '_', safe)
    return safe

def download_kessan_tanshin(company_code, target_dir, cookie_string, limit=None):
    """
    Download kessan-tanshin PDFs from Kabutan

    Args:
        company_code: Company stock code (e.g., '9252')
        target_dir: Directory to save PDFs
        cookie_string: Cookie string for authentication
        limit: Maximum number of PDFs to download (None for all)
    """
    # Setup
    os.makedirs(target_dir, exist_ok=True)

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Cookie': cookie_string
    }

    # Get finance page (where kessan-tanshin are listed)
    url = f'https://kabutan.jp/stock/finance?code={company_code}'
    print(f'Fetching finance page...')
    print(f'URL: {url}\n')

    response = requests.get(url, headers=headers)
    print(f'Status: {response.status_code}')

    soup = BeautifulSoup(response.content, 'html.parser')

    # Debug: Save HTML to file for inspection
    debug_file = os.path.join(target_dir, 'debug_page.html')
    with open(debug_file, 'wb') as f:
        f.write(response.content)
    print(f'\nDEBUG: Saved HTML to {debug_file}')

    # Debug: Check what we got
    print(f'DEBUG: Response content length: {len(response.content)} bytes')
    print(f'DEBUG: Total links found: {len(soup.find_all("a", href=True))}')

    # Find all links and look for any with dates (which indicate financial reports)
    all_links = soup.find_all('a', href=True)
    print(f'\nDEBUG: Links with dates (YY/MM/DD pattern):')
    date_pattern = re.compile(r'\d{2,4}/\d{2}/\d{2}')
    for i, link in enumerate(all_links):
        text = link.get_text(strip=True)
        if date_pattern.search(text):
            print(f'  Found date link: {text[:80]} -> {link["href"][:80]}')

    # Find all PDF links with date pattern (these are financial reports)
    kessan_links = []
    date_pattern = re.compile(r'\d{2,4}/\d{2}/\d{2}')
    seen_urls = set()  # To avoid duplicates

    for link in soup.find_all('a', href=True):
        text = link.get_text(strip=True)
        href = link['href']

        # Look for date pattern in text AND PDF link in href
        if date_pattern.search(text) and '/disclosures/pdf/' in href:
            full_url = urljoin('https://kabutan.jp', href)

            # Avoid duplicates
            if full_url not in seen_urls:
                seen_urls.add(full_url)
                kessan_links.append({
                    'text': text,
                    'url': full_url,
                    'date': text  # The text is the date
                })

    print(f'\nFound {len(kessan_links)} financial report documents')

    if limit:
        kessan_links = kessan_links[:limit]
        print(f'Limiting to first {limit} documents\n')

    # Download each PDF
    downloaded = 0
    errors = 0

    for i, item in enumerate(kessan_links, 1):
        try:
            print(f'\n[{i}/{len(kessan_links)}] Processing: {item["text"][:50]}...')
            print(f'  URL: {item["url"]}')

            # The URL itself IS the PDF (Kabutan's structure)
            # Download PDF directly
            print(f'  Downloading PDF...')
            pdf_response = requests.get(item['url'], headers=headers)

            # Verify it's a PDF
            if pdf_response.headers.get('Content-Type') == 'application/pdf':
                # Create filename with date from link
                date_str = item['date'].replace('/', '-')
                # Extract fiscal year from URL if possible
                url_parts = item['url'].split('/')
                doc_id = url_parts[-2] if len(url_parts) >= 2 else 'unknown'
                filename = f'{company_code}_kessan_{date_str}_{doc_id}.pdf'
                filepath = os.path.join(target_dir, filename)

                # Save PDF
                with open(filepath, 'wb') as f:
                    f.write(pdf_response.content)

                size_kb = len(pdf_response.content) / 1024
                print(f'  [OK] Downloaded: {filename} ({size_kb:.1f} KB)')
                downloaded += 1
            else:
                content_type = pdf_response.headers.get('Content-Type', 'unknown')
                print(f'  [ERROR] Not a PDF (Content-Type: {content_type})')
                errors += 1

            # Be polite to server
            time.sleep(1)

        except Exception as e:
            print(f'  [ERROR] {str(e)}')
            errors += 1

    # Summary
    print(f'\n{"="*60}')
    print(f'SUMMARY:')
    print(f'  Downloaded: {downloaded}')
    print(f'  Errors: {errors}')
    print(f'  Total processed: {len(kessan_links)}')
    print(f'  Saved to: {target_dir}')
    print(f'{"="*60}')

    return downloaded

if __name__ == '__main__':
    # Configuration
    COMPANY_CODE = '9252'  # ラストワンマイル
    TARGET_DIR = r'G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\9252_ラストワンマイル\data\kabutan_kessantanshin'

    # Cookie string from browser
    COOKIE_STRING = "kensaku_stock_url=; _gcl_au=1.1.1967896814.1765143985; SIT-e90c9ba9-b7f1-4c7f-a705-76d4af95a310=%7B%22data%22%3A%22H4sIAAAAAAAAA6tWyknMS1eyUspKjPcKUNJRKihNik8sUbIyNDczNDQ0NrU0szQ311EqSy0CKjLUMwAqSUxOhikxNTQxtrQwrQUA%2Feuf0kcAAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; __gads=ID=f8363b5d0f138027:T=1765143985:RT=1765143985:S=ALNI_MZVyDC8VLdmNMMh9WjXHUgQECUHig; __gpi=UID=000011c5061801ab:T=1765143985:RT=1765143985:S=ALNI_MZ46gaH8unCabtVhMg7XP9o3TWJNQ; __eoi=ID=d7074bf21b7c09b4:T=1765143985:RT=1765143985:S=AA-Afja-77nq662mxjBq_KuFR2eL; cookie_consent_data=%7B%22consent_id%22%3A%22CST-133640d6-3c96-4ee8-9102-ad9ed4090855%22%2C%22data%22%3A%22H4sIAAAAAAAAA3VQyW6DMBD9lzmDhBWIMTeaU3NJlfaGImvwEjm1AOGhi6r%2Be02IWqS2x3mb3psPCI6MdBoqeLx%2FSo3IlGhRpC23LM0VtynyrEj5VudoRYEblkECl2mU5o0kElSMbwuWb0RZLPg1ay8Uy2alG6RGQqgaOBa2LHnE9g%2BQdJP3pwRU38kWQ2zQ2f4%2FEcrfuail8hhCxGrv67MJVzCe6L3E5VZIMhDSFGVNAzuW5bN5jk1YEo2v%2BB5qRe7FwCmJApHjWnAY6DDRQhmT%2FUXdNtzqr3%2FxXXXV76faHSttZKPdujGQ1C4M8rnt4oBd3wXT0dGcXSAzGg2fX0cnvWanAQAA%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; _im_vid=01KBXCFFCTG4F6QP81FQAD8MAZ; _ga=GA1.1.853440215.1765143986; met_session=1b28b02047c50e237c09f616466b42af9e78d214; _clck=1446v1n%5E2%5Eg1n%5E0%5E2167; _unv_id=_unv_id; FPLC=qddgQdxWl7Urduf5WvHx66i5noiiryUvzRVUYWKTnAHfP84xYSWTJk7K3p8nq4cJqX4Q6vpCS0Oo5KxtkWwqIzUEExpNVG0A%2FTkZpOpJYki2z3sGWtUyXvn0RFu5QA%3D%3D; _im_vid.1007135=01kbxcfgbk7gd4ne; _ga_QS6D4V0TQ9=GS2.1.s1765143985$o1$g1$t1765144155$j57$l0$h0; _ga_H7DJK5BYFD=GS2.1.s1765143985$o1$g1$t1765144155$j57$l0$h127374537; _clsk=553jqb%5E1765144156785%5E2%5E1%5Eh.clarity.ms%2Fcollect; _ga_T4WG70S1DQ=GS2.1.s1765143985$o1$g1$t1765144157$j55$l0$h572568731; __qca=I0-1132174642-1765144157163; _unv_aid=b9cbec019e3d0e74579dc18cea1477ef; cto_bundle=doWNuV95SHBSTURYQmVsUTBtVXpxWjJXY3B6RUczSTFES3NnVmhzY2FzcHJESVZHTHg1YkpQZ3ROYUI5SlklMkZOblR2dDZHbGM0a0dscm5Za0xUNVptUGtlYVpUV1hyd2xrNVFwVVhlZUllY2l0SWZOVlZMNiUyQlNuaEJ6a1BiRjhOUWtvcGRHa0ZheFZadmJPcXRkWiUyQk9ENGk3Q3clM0QlM0Q"

    print("="*60)
    print("Kabutan Financial Report Downloader (Direct Method)")
    print(f"Company: {COMPANY_CODE} (ラストワンマイル)")
    print(f"Target Directory: {TARGET_DIR}")
    print("="*60)

    # Download all kessan-tanshin PDFs
    download_kessan_tanshin(COMPANY_CODE, TARGET_DIR, COOKIE_STRING)
