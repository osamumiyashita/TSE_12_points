import os
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
from datetime import datetime, timedelta
import re

# Set encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Target directory
target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\宝様‗講演\20250819会社別フォルダ\2334_イオレ\web"

# Base URL
base_url = "https://www.eole.co.jp"

def get_page_content(url):
    """Fetch page content"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = response.apparent_encoding or 'utf-8'
        if response.status_code == 200:
            return response.text
        else:
            print(f"Failed to fetch {url}: HTTP {response.status_code}")
            return None
    except Exception as e:
        print(f"Error fetching {url}: {str(e)}")
        return None

def find_pdf_links(html_content, base_url):
    """Extract PDF links from HTML content"""
    pdf_links = []
    if html_content:
        soup = BeautifulSoup(html_content, 'html.parser')

        # Find all links
        for link in soup.find_all('a', href=True):
            href = link['href']

            # Check if it's a PDF link
            if '.pdf' in href.lower():
                # Get the full URL
                full_url = urljoin(base_url, href)

                # Get link text for title
                title = link.get_text(strip=True) or "Untitled"

                # Try to find date from surrounding text or link
                date_text = ""
                parent = link.parent
                if parent:
                    parent_text = parent.get_text()
                    # Look for date patterns
                    date_patterns = [
                        r'(\d{4}年\d{1,2}月\d{1,2}日)',
                        r'(\d{4}/\d{1,2}/\d{1,2})',
                        r'(\d{4}-\d{1,2}-\d{1,2})',
                        r'(\d{4}年\d{1,2}月)',
                    ]
                    for pattern in date_patterns:
                        match = re.search(pattern, parent_text)
                        if match:
                            date_text = match.group(1)
                            break

                pdf_links.append({
                    'url': full_url,
                    'title': title,
                    'date': date_text
                })

    return pdf_links

def download_pdf(url, filename, target_dir):
    """Download a PDF file"""
    try:
        filepath = os.path.join(target_dir, filename)

        if os.path.exists(filepath):
            print(f"  ⚠ Skipping (already exists): {filename}")
            return True

        print(f"Downloading: {filename}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=60)

        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"  ✓ Successfully downloaded: {filename}")
            return True
        else:
            print(f"  ✗ Failed to download {filename}: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Error downloading {filename}: {str(e)}")
        return False

def main():
    print(f"Target directory: {target_dir}")
    print("Searching for EOLE IR PDFs...")
    print("=" * 80)

    # Ensure target directory exists
    os.makedirs(target_dir, exist_ok=True)

    # URLs to check
    urls_to_check = [
        "https://www.eole.co.jp/ir/library/",
        "https://www.eole.co.jp/ir/library/results.html",
        "https://www.eole.co.jp/ir/library/presentations.html",
        "https://www.eole.co.jp/ir/library/securities.html",
        "https://www.eole.co.jp/ir/library/reports.html",
        "https://www.eole.co.jp/ir/library/meeting.html",
        "https://www.eole.co.jp/ir/library/others.html",
        "https://www.eole.co.jp/ir/irnews/",
        "https://www.eole.co.jp/ir/financial/",
    ]

    all_pdf_links = []

    for url in urls_to_check:
        print(f"\nChecking: {url}")
        html_content = get_page_content(url)
        if html_content:
            pdf_links = find_pdf_links(html_content, base_url)
            if pdf_links:
                print(f"  Found {len(pdf_links)} PDF(s)")
                all_pdf_links.extend(pdf_links)
            else:
                print(f"  No PDFs found")
        time.sleep(1)  # Be respectful

    # Remove duplicates based on URL
    unique_pdfs = {}
    for pdf in all_pdf_links:
        if pdf['url'] not in unique_pdfs:
            unique_pdfs[pdf['url']] = pdf

    print(f"\n{'=' * 80}")
    print(f"Total unique PDFs found: {len(unique_pdfs)}")

    if unique_pdfs:
        print("\nDownloading PDFs...")
        successful = 0
        failed = []

        for i, (url, pdf_info) in enumerate(unique_pdfs.items(), 1):
            # Create filename
            filename = f"{i:03d}_{pdf_info['title'][:50]}.pdf"
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)

            if pdf_info['date']:
                filename = f"{pdf_info['date']}_{filename}"

            if download_pdf(url, filename, target_dir):
                successful += 1
            else:
                failed.append(pdf_info['title'])

            time.sleep(0.5)

        print(f"\n{'=' * 80}")
        print(f"Download Summary:")
        print(f"  Successfully downloaded: {successful}")
        print(f"  Failed downloads: {len(failed)}")

        if failed:
            print("\nFailed downloads:")
            for title in failed[:10]:  # Show first 10
                print(f"  - {title}")
    else:
        print("\nNo PDFs found on the website.")
        print("The website may require JavaScript or authentication to display content.")

    print(f"\nTarget directory: {target_dir}")

if __name__ == "__main__":
    main()