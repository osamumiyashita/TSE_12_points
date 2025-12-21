"""
Enhanced downloader for Starseeds IR PDFs
Searches both the main page and individual IR news articles
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime
import re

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

def get_article_links(page_url):
    """Extract article links from IR news page"""
    article_links = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(page_url, headers=headers, timeout=30)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or 'utf-8'

        soup = BeautifulSoup(response.text, 'html.parser')

        # Look for article links - common patterns
        # Try various selectors that typically contain article links
        selectors = [
            'article a',
            '.news-list a',
            '.ir-news a',
            '.post a',
            '.entry-title a',
            'h2 a',
            'h3 a',
            '.news_list a',
            '.list-item a'
        ]

        for selector in selectors:
            for link in soup.select(selector):
                href = link.get('href')
                if href:
                    full_url = urljoin(page_url, href)
                    # Filter out unwanted links (categories, tags, etc.)
                    if not any(x in full_url for x in ['#', 'category/', 'tag/', 'page/', '.pdf']):
                        if 'starseeds.co.jp' in full_url:
                            article_links.append(full_url)

        # Also try to find links with IR-related text
        for link in soup.find_all('a', href=True):
            text = link.get_text(strip=True)
            href = link['href']
            if any(keyword in text for keyword in ['IR', '決算', '開示', '適時開示', 'お知らせ']):
                full_url = urljoin(page_url, href)
                if 'starseeds.co.jp' in full_url and not full_url.endswith('.pdf'):
                    article_links.append(full_url)

        return list(set(article_links))  # Remove duplicates
    except Exception as e:
        print(f"Error fetching article links from {page_url}: {e}")
        return []

def get_pdf_links_from_page(page_url, check_articles=False):
    """Extract PDF links from a page and optionally from linked articles"""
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

        # Check for PDF links with text indicators
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True).lower()
            if ('pdf' in text or '資料' in text or 'ダウンロード' in text):
                full_url = urljoin(page_url, href)
                if full_url not in pdf_links:
                    # Check if this might be a PDF
                    try:
                        head_response = requests.head(full_url, headers=headers, timeout=10, allow_redirects=True)
                        content_type = head_response.headers.get('Content-Type', '')
                        if 'pdf' in content_type.lower():
                            pdf_links.append(full_url)
                    except:
                        pass

        # If check_articles is True, also check individual article pages
        if check_articles:
            article_links = get_article_links(page_url)
            print(f"Found {len(article_links)} article links to check for PDFs...")

            for i, article_url in enumerate(article_links[:10], 1):  # Limit to first 10 articles to avoid too many requests
                print(f"  Checking article {i}/{min(10, len(article_links))}: {article_url}")
                article_pdfs = get_pdf_links_from_page(article_url, check_articles=False)
                pdf_links.extend(article_pdfs)
                time.sleep(0.5)  # Be polite to the server

        return list(set(pdf_links))  # Remove duplicates
    except Exception as e:
        print(f"Error fetching page {page_url}: {e}")
        return []

def sanitize_filename(filename):
    """Sanitize filename for Windows filesystem"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    # Limit length
    if len(filename) > 200:
        name, ext = os.path.splitext(filename)
        filename = name[:196] + ext
    return filename

def main():
    # Target directory
    target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3083_スターシーズ\data\pdf\web-ir"

    # Create directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    # Main IR news page
    main_url = "https://starseeds.co.jp/ir-news/"

    print(f"Enhanced PDF downloader for Starseeds IR")
    print(f"Main URL: {main_url}")
    print(f"Target directory: {target_dir}")
    print("=" * 80)

    # Collect all PDF links
    all_pdf_links = []

    # Get PDFs from main page and its articles
    print("\n[1] Checking main IR news page and articles...")
    main_pdfs = get_pdf_links_from_page(main_url, check_articles=True)
    all_pdf_links.extend(main_pdfs)

    # Check additional pages
    print("\n[2] Checking additional pages...")
    additional_pages = [
        "https://starseeds.co.jp/ir-news/page/2/",
        "https://starseeds.co.jp/ir-news/page/3/",
        "https://starseeds.co.jp/ir-news/page/4/",
        "https://starseeds.co.jp/ir-news/page/5/",
        "https://starseeds.co.jp/ir/",
        "https://starseeds.co.jp/company/",
    ]

    for page_url in additional_pages:
        print(f"  Checking: {page_url}")
        try:
            page_pdfs = get_pdf_links_from_page(page_url, check_articles=False)
            all_pdf_links.extend(page_pdfs)
            if page_pdfs:
                print(f"    Found {len(page_pdfs)} PDFs")
        except:
            print(f"    Could not access this page")

    # Remove duplicates
    all_pdf_links = list(set(all_pdf_links))

    if not all_pdf_links:
        print("\nNo PDF links found.")
        return

    print(f"\n{'=' * 80}")
    print(f"Total unique PDFs found: {len(all_pdf_links)}")
    print("=" * 80)

    # Check existing files to avoid re-downloading
    existing_files = set(os.listdir(target_dir))

    # Download each PDF
    downloaded_count = 0
    skipped_count = 0

    for i, pdf_url in enumerate(all_pdf_links, 1):
        # Generate filename from URL
        parsed_url = urlparse(pdf_url)
        filename = os.path.basename(parsed_url.path)

        # If no filename, generate one
        if not filename or not filename.endswith('.pdf'):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"starseeds_ir_{timestamp}_{i}.pdf"

        # Sanitize filename
        filename = sanitize_filename(filename)

        # Check if file already exists
        if filename in existing_files:
            print(f"\n[{i}/{len(all_pdf_links)}] Skipping (already exists): {filename}")
            skipped_count += 1
            continue

        # Ensure unique filename if needed
        save_path = os.path.join(target_dir, filename)
        if os.path.exists(save_path):
            base, ext = os.path.splitext(filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{base}_{timestamp}{ext}"
            save_path = os.path.join(target_dir, filename)

        print(f"\n[{i}/{len(all_pdf_links)}] Downloading: {pdf_url}")
        print(f"  Saving as: {filename}")
        if download_pdf(pdf_url, save_path):
            downloaded_count += 1

        # Small delay between downloads
        if i < len(all_pdf_links):
            time.sleep(1)

    print("\n" + "=" * 80)
    print(f"Download complete!")
    print(f"  New files downloaded: {downloaded_count}")
    print(f"  Files skipped (already exist): {skipped_count}")
    print(f"  Total PDFs in directory: {len(os.listdir(target_dir))}")
    print(f"  Directory: {target_dir}")

if __name__ == "__main__":
    main()