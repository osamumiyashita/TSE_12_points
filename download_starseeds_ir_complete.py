"""
Complete downloader for Starseeds IR PDFs
Specifically designed for the IR news page structure
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from datetime import datetime
import re

def download_pdf(url, save_path):
    """Download a PDF file from URL to save_path"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/pdf,*/*',
            'Referer': 'https://starseeds.co.jp/'
        }

        # Handle potential redirects
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        response.raise_for_status()

        # Check if we actually got a PDF
        content_type = response.headers.get('Content-Type', '')
        if 'pdf' not in content_type.lower() and not response.content.startswith(b'%PDF'):
            print(f"  [WARN] Not a PDF: {content_type}")
            return False

        with open(save_path, 'wb') as f:
            f.write(response.content)

        file_size = os.path.getsize(save_path)
        print(f"  [OK] Downloaded: {os.path.basename(save_path)} ({file_size:,} bytes)")
        return True
    except Exception as e:
        print(f"  [ERROR] Failed: {str(e)[:100]}")
        return False

def extract_date_from_text(text):
    """Extract date from Japanese IR text"""
    # Try various date patterns
    patterns = [
        r'(\d{4})[年\.](\d{1,2})[月\.](\d{1,2})',  # 2025年12月19日 or 2025.12.19
        r'(\d{4})/(\d{1,2})/(\d{1,2})',  # 2025/12/19
        r'令和(\d+)年(\d{1,2})月(\d{1,2})',  # 令和7年12月19日
        r'平成(\d+)年(\d{1,2})月(\d{1,2})',  # 平成年月日
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            if '令和' in text:
                year = 2018 + int(match.group(1))
                return f"{year}{match.group(2).zfill(2)}{match.group(3).zfill(2)}"
            elif '平成' in text:
                year = 1988 + int(match.group(1))
                return f"{year}{match.group(2).zfill(2)}{match.group(3).zfill(2)}"
            else:
                return f"{match.group(1)}{match.group(2).zfill(2)}{match.group(3).zfill(2)}"
    return ""

def create_filename_from_info(text, url, date=""):
    """Create a meaningful filename from the text and URL"""
    # Extract key information from the text
    if not date:
        date = extract_date_from_text(text)

    # Clean up the text for filename
    clean_text = text
    # Remove common prefixes
    clean_text = re.sub(r'^(適時開示|週刊紙|月次速報|決算短信|)', '', clean_text)
    # Remove file size indicators
    clean_text = re.sub(r'\(\d+KB\)|\[\d+KB\]|PDF', '', clean_text)
    # Remove special characters
    clean_text = re.sub(r'[<>:"/\\|?*\[\]()]', '', clean_text)
    clean_text = re.sub(r'\s+', '_', clean_text.strip())

    # Limit length
    if len(clean_text) > 80:
        clean_text = clean_text[:80]

    # Combine date and text
    if date:
        filename = f"{date}_{clean_text}.pdf"
    else:
        filename = f"{clean_text}.pdf"

    # Ensure valid filename
    filename = filename.replace('__', '_').strip('_')
    if not filename or filename == '.pdf':
        # Use URL as fallback
        url_name = os.path.basename(urlparse(url).path)
        if url_name and url_name != '':
            filename = url_name
        else:
            filename = f"starseeds_ir_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    if not filename.endswith('.pdf'):
        filename += '.pdf'

    return filename

def get_all_ir_pdfs(base_url):
    """Get all PDF links from the IR news pages"""
    all_pdfs = []

    # Check multiple pages
    for page_num in range(1, 20):  # Check up to 20 pages
        if page_num == 1:
            url = base_url
        else:
            url = f"{base_url}page/{page_num}/"

        print(f"\nChecking page {page_num}: {url}")

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ja,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }

            response = requests.get(url, headers=headers, timeout=30)

            # Check if page exists
            if response.status_code == 404:
                print(f"  Page {page_num} not found (404)")
                break

            response.raise_for_status()
            response.encoding = response.apparent_encoding or 'utf-8'

            soup = BeautifulSoup(response.text, 'html.parser')

            # Look for news items/articles
            pdf_count = 0

            # Method 1: Direct PDF links
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '.pdf' in href.lower():
                    full_url = urljoin(url, href)
                    text = link.get_text(strip=True)

                    # Get parent text if link text is empty
                    if not text or text in ['PDF', 'pdf', 'ダウンロード']:
                        parent = link.parent
                        if parent:
                            text = parent.get_text(strip=True)

                    # Get date from surrounding context
                    date = ""
                    # Look for date in parent elements
                    for parent in link.parents:
                        parent_text = parent.get_text(strip=True)
                        date = extract_date_from_text(parent_text)
                        if date:
                            break

                    all_pdfs.append({
                        'url': full_url,
                        'text': text[:200],  # Limit text length
                        'date': date
                    })
                    pdf_count += 1

            # Method 2: Look for PDF badges and their associated links
            pdf_indicators = soup.find_all(text=re.compile(r'PDF|\(\d+KB\)'))
            for indicator in pdf_indicators:
                parent = indicator.parent
                if parent and parent.name == 'a':
                    href = parent.get('href')
                    if href:
                        full_url = urljoin(url, href)
                        text = parent.get_text(strip=True)

                        # Get broader context
                        grandparent = parent.parent
                        if grandparent:
                            context_text = grandparent.get_text(strip=True)
                            date = extract_date_from_text(context_text)
                        else:
                            date = extract_date_from_text(text)

                        all_pdfs.append({
                            'url': full_url,
                            'text': text[:200],
                            'date': date
                        })
                        pdf_count += 1

            # Method 3: Check for TDnet links (common for Japanese IR)
            tdnet_links = soup.find_all('a', href=re.compile(r'tdnet'))
            for link in tdnet_links:
                href = link['href']
                if href:
                    full_url = urljoin(url, href)
                    text = link.get_text(strip=True)

                    # Get date
                    parent_text = ""
                    for parent in link.parents:
                        parent_text = parent.get_text(strip=True)
                        if len(parent_text) > len(text) and len(parent_text) < 500:
                            break

                    date = extract_date_from_text(parent_text)

                    all_pdfs.append({
                        'url': full_url,
                        'text': text[:200] if text else parent_text[:200],
                        'date': date
                    })
                    pdf_count += 1

            print(f"  Found {pdf_count} PDF links on this page")

            # If no PDFs found and it's not the first page, we might have reached the end
            if pdf_count == 0 and page_num > 1:
                print("  No PDFs found, assuming end of content")
                break

            # Small delay between pages
            time.sleep(1)

        except requests.exceptions.HTTPError as e:
            if '404' in str(e):
                print(f"  Page {page_num} not found")
                break
            else:
                print(f"  HTTP Error: {e}")
                continue
        except Exception as e:
            print(f"  Error: {e}")
            continue

    return all_pdfs

def main():
    # Target directory
    target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3083_スターシーズ\data\pdf\web-ir"

    # Create directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    print("="*80)
    print("Starseeds Complete IR PDF Downloader")
    print("="*80)
    print(f"Target directory: {target_dir}")
    print("="*80)

    # Get all PDFs from IR news
    base_url = "https://starseeds.co.jp/ir-news/"
    all_pdfs = get_all_ir_pdfs(base_url)

    # Remove duplicates based on URL
    unique_pdfs = {}
    for pdf in all_pdfs:
        url = pdf['url']
        if url not in unique_pdfs:
            unique_pdfs[url] = pdf

    print(f"\n{'='*80}")
    print(f"Found {len(unique_pdfs)} unique PDFs to download")
    print("="*80)

    if not unique_pdfs:
        print("\nNo PDFs found. The website might have changed its structure.")
        return

    # Get existing files
    existing_files = set(os.listdir(target_dir))

    # Download PDFs
    downloaded = 0
    skipped = 0
    failed = 0

    for i, (url, pdf_info) in enumerate(unique_pdfs.items(), 1):
        text = pdf_info['text']
        date = pdf_info['date']

        print(f"\n[{i}/{len(unique_pdfs)}] Processing:")
        print(f"  Text: {text[:80]}...")
        print(f"  URL: {url}")

        # Create filename
        filename = create_filename_from_info(text, url, date)

        # Check if already exists (fuzzy match)
        skip = False
        for existing in existing_files:
            if date and date in existing:
                # Check if similar content
                if any(word in existing for word in text.split()[:3] if len(word) > 2):
                    print(f"  [SKIP] Similar file exists: {existing}")
                    skipped += 1
                    skip = True
                    break

        if skip:
            continue

        # Full path
        save_path = os.path.join(target_dir, filename)

        # Make unique if needed
        if os.path.exists(save_path):
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(save_path):
                filename = f"{base}_{counter}{ext}"
                save_path = os.path.join(target_dir, filename)
                counter += 1

        # Download
        if download_pdf(url, save_path):
            downloaded += 1
        else:
            failed += 1

        # Delay between downloads
        time.sleep(0.5)

    # Final summary
    print("\n" + "="*80)
    print("DOWNLOAD COMPLETE")
    print("="*80)
    print(f"  Successfully downloaded: {downloaded}")
    print(f"  Skipped (similar exists): {skipped}")
    print(f"  Failed downloads: {failed}")
    print(f"  Total files in directory: {len(os.listdir(target_dir))}")
    print(f"\nAll files saved to:\n{target_dir}")

if __name__ == "__main__":
    main()