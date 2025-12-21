#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check what PDFs are actually available on Kabutan for 7042
"""

import requests
from bs4 import BeautifulSoup
import re
from pathlib import Path

def check_kabutan_page(company_code='7042'):
    """Check Kabutan page for available PDFs"""

    url = f"https://kabutan.jp/stock/finance?code={company_code}&mode=k"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3',
        'Referer': 'https://kabutan.jp/'
    }

    print(f"Checking Kabutan page: {url}\n")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all links
        all_links = soup.find_all('a', href=True)

        pdf_links = []
        kessan_links = []

        for link in all_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)

            # Check for PDF links
            if '.pdf' in href.lower():
                pdf_links.append({'href': href, 'text': text})

            # Check for Kessan related links
            if any(keyword in text for keyword in ['決算短信', '決算', '短信', '四半期', '通期']):
                kessan_links.append({'href': href, 'text': text})

        # Also look for disclosure/TDnet links
        disclosure_links = []
        for link in all_links:
            href = link.get('href', '')
            if any(keyword in href.lower() for keyword in ['disclosure', 'tdnet', 'tse.or.jp']):
                text = link.get_text(strip=True)
                if text:  # Only if there's visible text
                    disclosure_links.append({'href': href, 'text': text})

        # Check for date patterns that might indicate financial reports
        date_pattern = re.compile(r'(\d{4})[/年.-](\d{1,2})[/月.-](\d{1,2})')
        dated_links = []

        for link in all_links:
            text = link.get_text(strip=True)
            if date_pattern.search(text):
                href = link.get('href', '')
                if href and not href.startswith('#'):
                    dated_links.append({'href': href, 'text': text})

        # Print findings
        print("="*60)
        print("FINDINGS:")
        print("="*60)

        print(f"\n1. Direct PDF Links Found: {len(pdf_links)}")
        if pdf_links:
            for i, link in enumerate(pdf_links[:5], 1):
                print(f"   {i}. Text: {link['text'][:50]}")
                print(f"      URL: {link['href'][:80]}")

        print(f"\n2. Kessan-related Links Found: {len(kessan_links)}")
        if kessan_links:
            for i, link in enumerate(kessan_links[:10], 1):
                print(f"   {i}. {link['text'][:80]}")
                print(f"      URL: {link['href'][:80]}")

        print(f"\n3. Disclosure/TDnet Links Found: {len(disclosure_links)}")
        if disclosure_links:
            for i, link in enumerate(disclosure_links[:5], 1):
                print(f"   {i}. {link['text'][:80]}")
                print(f"      URL: {link['href'][:80]}")

        print(f"\n4. Links with Dates (potential reports): {len(dated_links)}")
        if dated_links:
            for i, link in enumerate(dated_links[:10], 1):
                print(f"   {i}. {link['text'][:80]}")

        # Look for specific sections in the HTML
        print("\n" + "="*60)
        print("CHECKING PAGE STRUCTURE:")
        print("="*60)

        # Check for kessan section
        kessan_section = soup.find_all(text=re.compile('決算'))
        print(f"\nFound {len(kessan_section)} occurrences of '決算' in the page")

        # Check for financial data tables
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables in the page")

        # Save the page HTML for manual inspection
        output_file = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\kabutan_page_7042.html")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"\nPage HTML saved to: {output_file}")

        return pdf_links, kessan_links, disclosure_links

    except Exception as e:
        print(f"Error accessing Kabutan: {e}")
        return [], [], []

def main():
    print("="*60)
    print("Kabutan PDF Availability Checker for 7042")
    print("="*60)

    pdf_links, kessan_links, disclosure_links = check_kabutan_page('7042')

    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)

    if not pdf_links and not kessan_links:
        print("\n⚠️ No direct PDF or Kessan links found on the page.")
        print("This might mean:")
        print("  1. The PDFs are behind a login wall")
        print("  2. The PDFs are loaded dynamically with JavaScript")
        print("  3. The links are in a different format than expected")
        print("\nRecommendation: Use Selenium with proper login credentials")
    else:
        print(f"\n✓ Found {len(pdf_links)} PDF links and {len(kessan_links)} Kessan links")
        print("These can potentially be downloaded programmatically")

if __name__ == "__main__":
    main()