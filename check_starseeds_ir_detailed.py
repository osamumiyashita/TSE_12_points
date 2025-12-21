"""
Check Starseeds IR pages for all available PDFs and documents
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

def check_page_for_pdfs(url):
    """Check a specific page for PDFs and document links"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or 'utf-8'

        soup = BeautifulSoup(response.text, 'html.parser')

        print(f"\nChecking: {url}")
        print("-" * 60)

        # Find all links
        pdf_links = []
        doc_links = []

        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            full_url = urljoin(url, href)

            # Check for PDFs
            if href.lower().endswith('.pdf'):
                pdf_links.append((text, full_url))
                print(f"  [PDF] {text[:50] if text else 'No text'}")
                print(f"        {full_url}")

            # Check for document-related links
            elif any(keyword in text.lower() for keyword in ['決算', '有価証券', '開示', '報告書', '資料', 'ir', '説明会']):
                if 'starseeds.co.jp' in full_url and not any(x in full_url for x in ['#', 'mailto:', 'tel:']):
                    doc_links.append((text, full_url))

        if doc_links:
            print("\n  Document-related links found:")
            for text, link in doc_links[:10]:  # Show first 10
                print(f"    - {text[:50]}: {link}")

        return pdf_links

    except Exception as e:
        print(f"Error accessing {url}: {e}")
        return []

def main():
    # URLs to check
    urls_to_check = [
        "https://starseeds.co.jp/ir-news/",
        "https://starseeds.co.jp/ir/",
        "https://starseeds.co.jp/ir-library/",
        "https://starseeds.co.jp/ir-financial-results/",
        "https://starseeds.co.jp/ir-earnings_report/",
        "https://starseeds.co.jp/ir-disclosure-documents/",
        "https://starseeds.co.jp/ir-calendar/",
        "https://starseeds.co.jp/company/",
        "https://starseeds.co.jp/investors/",
    ]

    print("Detailed check of Starseeds IR pages")
    print("=" * 60)

    all_pdfs = []

    for url in urls_to_check:
        pdfs = check_page_for_pdfs(url)
        all_pdfs.extend(pdfs)
        time.sleep(1)  # Be polite

    # Remove duplicates based on URL
    unique_pdfs = {}
    for text, url in all_pdfs:
        if url not in unique_pdfs:
            unique_pdfs[url] = text

    print("\n" + "=" * 60)
    print(f"Summary: Found {len(unique_pdfs)} unique PDF files")
    print("=" * 60)

    if unique_pdfs:
        print("\nAll unique PDFs found:")
        for i, (url, text) in enumerate(unique_pdfs.items(), 1):
            print(f"\n{i}. {text[:50] if text else 'No description'}")
            print(f"   {url}")

if __name__ == "__main__":
    main()