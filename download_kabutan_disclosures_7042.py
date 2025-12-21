#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download actual PDFs from Kabutan disclosure links for 7042
"""

import requests
from bs4 import BeautifulSoup
import re
from pathlib import Path
import time

def download_pdf(url, output_path, headers):
    """Download a PDF file from URL"""
    try:
        # First try to get the disclosure page
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()

        # Parse the page to find the actual PDF link
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Look for PDF links in the disclosure page
        pdf_links = []

        # Method 1: Direct PDF links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if '.pdf' in href.lower():
                pdf_links.append(href)

        # Method 2: iframe sources (PDFs are often in iframes)
        for iframe in soup.find_all('iframe'):
            src = iframe.get('src', '')
            if src and '.pdf' in src.lower():
                pdf_links.append(src)

        # Method 3: Check for embedded object tags
        for obj in soup.find_all('object'):
            data = obj.get('data', '')
            if data and '.pdf' in data.lower():
                pdf_links.append(data)

        # If we found PDF links, download the first one
        if pdf_links:
            pdf_url = pdf_links[0]
            if not pdf_url.startswith('http'):
                # Make it absolute
                if pdf_url.startswith('/'):
                    pdf_url = 'https://kabutan.jp' + pdf_url
                else:
                    # Relative to current URL
                    base_url = '/'.join(url.split('/')[:-1])
                    pdf_url = base_url + '/' + pdf_url

            print(f"  Found PDF URL: {pdf_url}")

            # Download the actual PDF
            pdf_resp = requests.get(pdf_url, headers=headers, timeout=60)
            pdf_resp.raise_for_status()

            if len(pdf_resp.content) > 1000:  # Make sure it's not empty
                with open(output_path, 'wb') as f:
                    f.write(pdf_resp.content)
                return True, len(pdf_resp.content)

        # If no PDF link found, check if the response itself is a PDF
        if 'application/pdf' in resp.headers.get('Content-Type', ''):
            if len(resp.content) > 1000:
                with open(output_path, 'wb') as f:
                    f.write(resp.content)
                return True, len(resp.content)

        # Try appending common PDF filename patterns
        common_patterns = [
            'S100.pdf',
            'document.pdf',
            'kessan.pdf',
            'report.pdf'
        ]

        for pattern in common_patterns:
            try:
                test_url = url.rstrip('/') + '/' + pattern
                pdf_resp = requests.get(test_url, headers=headers, timeout=30)
                if pdf_resp.status_code == 200 and len(pdf_resp.content) > 1000:
                    with open(output_path, 'wb') as f:
                        f.write(pdf_resp.content)
                    return True, len(pdf_resp.content)
            except:
                continue

        return False, 0

    except Exception as e:
        print(f"  Error downloading: {e}")
        return False, 0

def download_kabutan_disclosure_pdfs(company_code='7042'):
    """Download PDFs from Kabutan disclosure links"""

    output_dir = Path(
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
    ) / f"web_search_listed_companies/{company_code}_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Output directory: {output_dir}\n")

    # First, get the finance page to find disclosure links
    url = f"https://kabutan.jp/stock/finance?code={company_code}&mode=k"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3',
        'Referer': 'https://kabutan.jp/'
    }

    print(f"Fetching Kabutan page: {url}\n")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find disclosure links
        disclosure_links = []

        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)

            # Look for disclosure URLs
            if 'disclosure' in href.lower() and '/pdf/' in href:
                # Extract date from URL (format: /20240515/)
                date_match = re.search(r'/(\d{8})/', href)
                if date_match:
                    date_str = date_match.group(1)
                    year = date_str[:4]
                    month = date_str[4:6]
                    day = date_str[6:8]

                    disclosure_links.append({
                        'url': href if href.startswith('http') else f'https://kabutan.jp{href}',
                        'date': date_str,
                        'year': year,
                        'month': month,
                        'day': day,
                        'text': text
                    })

        # Sort by date
        disclosure_links.sort(key=lambda x: x['date'], reverse=True)

        print(f"Found {len(disclosure_links)} disclosure links\n")

        # Download PDFs
        downloaded_files = []

        for i, link_info in enumerate(disclosure_links, 1):
            print(f"{i}. Processing disclosure from {link_info['date']} ({link_info['text']})")
            print(f"   URL: {link_info['url']}")

            # Determine fiscal year and quarter
            year = int(link_info['year'])
            month = int(link_info['month'])

            # Japanese fiscal year (April to March)
            if month >= 4:
                fy_year = year
            else:
                fy_year = year - 1

            # Determine quarter
            if month in [5]:  # May - Full year report
                report_type = "Full"
                fy = f"FY{fy_year}"
            elif month in [8]:  # August - Q1
                report_type = "Q1"
                fy = f"FY{fy_year + 1}"
            elif month in [11]:  # November - Q2
                report_type = "Q2"
                fy = f"FY{fy_year + 1}"
            elif month in [2]:  # February - Q3
                report_type = "Q3"
                fy = f"FY{fy_year + 1}"
            else:
                report_type = "Report"
                fy = f"FY{year}"

            filename = f"{company_code}_{fy}_{report_type}_{link_info['date']}.pdf"
            output_path = output_dir / filename

            # Skip if already exists and has content
            if output_path.exists() and output_path.stat().st_size > 1000:
                print(f"   [SKIP] Already exists: {filename} ({output_path.stat().st_size:,} bytes)")
                downloaded_files.append(str(output_path))
                continue

            # Download the PDF
            success, size = download_pdf(link_info['url'], output_path, headers)

            if success:
                print(f"   [OK] Downloaded: {filename} ({size:,} bytes)")
                downloaded_files.append(str(output_path))
            else:
                print(f"   [FAIL] Could not download PDF")

                # Try alternative URL pattern
                alt_url = link_info['url'] + 'S100.pdf'
                print(f"   Trying alternative URL: {alt_url}")
                success, size = download_pdf(alt_url, output_path, headers)

                if success:
                    print(f"   [OK] Downloaded with alt URL: {filename} ({size:,} bytes)")
                    downloaded_files.append(str(output_path))

            # Be polite
            time.sleep(1)

        return downloaded_files

    except Exception as e:
        print(f"Error accessing Kabutan: {e}")
        return []

def verify_pdfs(directory):
    """Verify all PDFs in the directory"""
    pdf_dir = Path(directory)
    pdf_files = list(pdf_dir.glob("*.pdf"))

    print("\n" + "="*60)
    print("PDF VERIFICATION")
    print("="*60)

    valid_pdfs = []
    invalid_pdfs = []

    for pdf_file in sorted(pdf_files):
        size = pdf_file.stat().st_size
        if size > 1000:
            valid_pdfs.append(pdf_file)
            print(f"[OK] {pdf_file.name}: {size:,} bytes")
        else:
            invalid_pdfs.append(pdf_file)
            print(f"[INVALID] {pdf_file.name}: {size} bytes (too small)")

    print(f"\nSummary:")
    print(f"  Valid PDFs: {len(valid_pdfs)}")
    print(f"  Invalid PDFs: {len(invalid_pdfs)}")

    return valid_pdfs, invalid_pdfs

def main():
    print("="*60)
    print("Kabutan Disclosure PDF Downloader for 7042")
    print("="*60 + "\n")

    # Download PDFs
    downloaded = download_kabutan_disclosure_pdfs('7042')

    print("\n" + "="*60)
    print(f"Downloaded {len(downloaded)} files")
    print("="*60)

    # Verify PDFs
    output_dir = Path(
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
    ) / "web_search_listed_companies/7042_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin"

    valid_pdfs, invalid_pdfs = verify_pdfs(output_dir)

    if invalid_pdfs:
        print("\n[WARNING] Some PDFs are invalid and need to be re-downloaded manually")

if __name__ == "__main__":
    main()