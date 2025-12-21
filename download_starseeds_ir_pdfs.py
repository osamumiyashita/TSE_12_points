"""
Download PDFs from Starseeds IR News page
https://starseeds.co.jp/ir-news/
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime

def download_pdf(url, save_path):
    """Download a PDF file from URL to save_path"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        with open(save_path, 'wb') as f:
            f.write(response.content)

        file_size = os.path.getsize(save_path)
        print(f"[OK] Downloaded: {os.path.basename(save_path)} ({file_size:,} bytes)")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to download {url}: {e}")
        return False

def get_pdf_links_from_page(page_url):
    """Extract PDF links from a page"""
    pdf_links = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(page_url, headers=headers, timeout=30)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or 'utf-8'

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all PDF links
        for link in soup.find_all('a', href=True):
            href = link['href']
            if href.lower().endswith('.pdf'):
                full_url = urljoin(page_url, href)
                pdf_links.append(full_url)

        # Also check for links that might point to PDFs but don't have .pdf extension
        # Look for common patterns like /ir/, /news/, /pdf/, etc.
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True).lower()
            if ('pdf' in text or '資料' in text or 'ダウンロード' in text) and href not in pdf_links:
                full_url = urljoin(page_url, href)
                # Check if this might be a PDF by sending a HEAD request
                try:
                    head_response = requests.head(full_url, headers=headers, timeout=10, allow_redirects=True)
                    content_type = head_response.headers.get('Content-Type', '')
                    if 'pdf' in content_type.lower():
                        pdf_links.append(full_url)
                except:
                    pass

        return pdf_links
    except Exception as e:
        print(f"Error fetching page {page_url}: {e}")
        return []

def main():
    # Target directory
    target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3083_スターシーズ\data\pdf\web-ir"

    # Create directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    # Main IR news page
    main_url = "https://starseeds.co.jp/ir-news/"

    print(f"Fetching PDFs from: {main_url}")
    print(f"Target directory: {target_dir}")
    print("-" * 80)

    # Get PDF links from main page
    pdf_links = get_pdf_links_from_page(main_url)

    # Also check for paginated content or archive pages
    # Try common patterns for IR news pages
    additional_pages = [
        "https://starseeds.co.jp/ir-news/page/2/",
        "https://starseeds.co.jp/ir-news/page/3/",
        "https://starseeds.co.jp/ir/",
        "https://starseeds.co.jp/ir/library/",
        "https://starseeds.co.jp/ir/kessan/",
    ]

    for page_url in additional_pages:
        print(f"\nChecking additional page: {page_url}")
        additional_links = get_pdf_links_from_page(page_url)
        pdf_links.extend(additional_links)

    # Remove duplicates
    pdf_links = list(set(pdf_links))

    if not pdf_links:
        print("No PDF links found on the page.")
        print("\nTrying to find IR-related links on the main page...")

        # Try to find IR section links
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(main_url, headers=headers, timeout=30)
        response.encoding = response.apparent_encoding or 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        print("\nAll links found on the page:")
        for link in soup.find_all('a', href=True)[:20]:  # Show first 20 links
            href = link['href']
            text = link.get_text(strip=True)
            if text:
                print(f"  - {text[:50]}: {href}")

        return

    print(f"\nFound {len(pdf_links)} PDF file(s) to download")
    print("-" * 80)

    # Download each PDF
    downloaded_count = 0
    for i, pdf_url in enumerate(pdf_links, 1):
        # Generate filename from URL
        parsed_url = urlparse(pdf_url)
        filename = os.path.basename(parsed_url.path)

        # If no filename, generate one
        if not filename or not filename.endswith('.pdf'):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"starseeds_ir_{timestamp}_{i}.pdf"

        # Ensure unique filename
        save_path = os.path.join(target_dir, filename)
        if os.path.exists(save_path):
            base, ext = os.path.splitext(filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{base}_{timestamp}{ext}"
            save_path = os.path.join(target_dir, filename)

        print(f"\n[{i}/{len(pdf_links)}] Downloading: {pdf_url}")
        if download_pdf(pdf_url, save_path):
            downloaded_count += 1

        # Small delay between downloads
        if i < len(pdf_links):
            time.sleep(1)

    print("\n" + "=" * 80)
    print(f"Download complete: {downloaded_count}/{len(pdf_links)} PDFs downloaded successfully")
    print(f"Files saved to: {target_dir}")

if __name__ == "__main__":
    main()