"""
Download ALL PDFs from Starseeds IR news pages
This script properly handles the dynamic content and pagination
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

def setup_driver():
    """Setup Chrome driver with appropriate options"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

    try:
        driver = webdriver.Chrome(options=chrome_options)
        return driver
    except:
        print("Chrome driver not found, trying without headless mode...")
        chrome_options = Options()
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        driver = webdriver.Chrome(options=chrome_options)
        return driver

def download_pdf(url, save_path):
    """Download a PDF file from URL to save_path"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://starseeds.co.jp/'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        with open(save_path, 'wb') as f:
            f.write(response.content)

        file_size = os.path.getsize(save_path)
        print(f"  [OK] Downloaded: {os.path.basename(save_path)} ({file_size:,} bytes)")
        return True
    except Exception as e:
        print(f"  [ERROR] Failed to download {url}: {e}")
        return False

def extract_pdfs_with_selenium(url):
    """Extract PDF links using Selenium to handle dynamic content"""
    pdf_links = []
    driver = None

    try:
        print(f"\nLoading page: {url}")
        driver = setup_driver()
        driver.get(url)

        # Wait for the page to load
        time.sleep(3)

        # Try to find PDF links in various ways
        # Method 1: Look for all links with .pdf extension
        links = driver.find_elements(By.TAG_NAME, "a")
        for link in links:
            try:
                href = link.get_attribute('href')
                if href and '.pdf' in href.lower():
                    text = link.text or link.get_attribute('title') or 'No description'
                    pdf_links.append((text.strip(), href))
            except:
                continue

        # Method 2: Look for PDF badges/indicators
        pdf_elements = driver.find_elements(By.XPATH, "//span[contains(text(), 'PDF')]/..")
        for elem in pdf_elements:
            try:
                href = elem.get_attribute('href')
                if href:
                    text = elem.text or 'No description'
                    pdf_links.append((text.strip(), href))
            except:
                continue

        # Method 3: Look for download links
        download_links = driver.find_elements(By.XPATH, "//a[contains(@class, 'download') or contains(@href, 'download') or contains(@href, '.pdf')]")
        for link in download_links:
            try:
                href = link.get_attribute('href')
                if href:
                    text = link.text or 'No description'
                    pdf_links.append((text.strip(), href))
            except:
                continue

        print(f"  Found {len(pdf_links)} PDF links on this page")

    except Exception as e:
        print(f"  Error extracting PDFs: {e}")
    finally:
        if driver:
            driver.quit()

    return pdf_links

def extract_pdfs_from_html(url):
    """Fallback method to extract PDFs using requests and BeautifulSoup"""
    pdf_links = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or 'utf-8'

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all links that might be PDFs
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)

            # Check if it's a PDF link
            if '.pdf' in href.lower():
                full_url = urljoin(url, href)
                pdf_links.append((text, full_url))
            # Check for PDF badges or text
            elif 'pdf' in text.lower():
                full_url = urljoin(url, href)
                # Verify if it's actually a PDF
                try:
                    head_response = requests.head(full_url, headers=headers, timeout=5, allow_redirects=True)
                    content_type = head_response.headers.get('Content-Type', '')
                    if 'pdf' in content_type.lower():
                        pdf_links.append((text, full_url))
                except:
                    pass

        # Look for tdnet links (common for Japanese IR)
        tdnet_pattern = r'https?://[^"\s]*tdnet[^"\s]*\.pdf'
        for match in re.finditer(tdnet_pattern, response.text):
            pdf_url = match.group()
            pdf_links.append(('TDnet PDF', pdf_url))

        print(f"  Found {len(pdf_links)} PDF links via HTML parsing")

    except Exception as e:
        print(f"  Error with HTML extraction: {e}")

    return pdf_links

def sanitize_filename(text, url):
    """Create a safe filename from text and URL"""
    # Try to extract date from text
    date_match = re.search(r'(\d{4})[\.年](\d{1,2})[\.月](\d{1,2})', text)
    date_str = ""
    if date_match:
        year, month, day = date_match.groups()
        date_str = f"{year}{month.zfill(2)}{day.zfill(2)}_"

    # Clean the text for filename
    clean_text = re.sub(r'[<>:"/\\|?*]', '_', text)
    clean_text = re.sub(r'\s+', '_', clean_text)
    clean_text = clean_text[:100]  # Limit length

    # If text is too short or empty, use URL
    if len(clean_text) < 5:
        clean_text = os.path.basename(urlparse(url).path).replace('.pdf', '')

    # Combine date and text
    filename = f"{date_str}{clean_text}.pdf"

    # Ensure it ends with .pdf
    if not filename.endswith('.pdf'):
        filename += '.pdf'

    return filename

def main():
    # Target directory
    target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3083_スターシーズ\data\pdf\web-ir"

    # Create directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    print("="*80)
    print("Starseeds IR PDF Downloader - Complete Version")
    print("="*80)
    print(f"Target directory: {target_dir}")

    # URLs to check - including pagination
    base_urls = [
        "https://starseeds.co.jp/ir-news/",
        "https://starseeds.co.jp/ir/",
        "https://starseeds.co.jp/ir-library/",
        "https://starseeds.co.jp/ir-disclosure-documents/",
        "https://starseeds.co.jp/ir-earnings_report/",
        "https://starseeds.co.jp/ir-financial-results/"
    ]

    # Also check paginated content
    paginated_urls = []
    for base_url in ["https://starseeds.co.jp/ir-news/"]:
        for page in range(1, 11):  # Check first 10 pages
            if page == 1:
                paginated_urls.append(base_url)
            else:
                paginated_urls.append(f"{base_url}page/{page}/")

    all_urls = list(set(base_urls + paginated_urls))

    # Collect all PDF links
    all_pdf_links = {}  # Use dict to avoid duplicates

    print("\n" + "="*80)
    print("Step 1: Searching for PDFs across all pages")
    print("="*80)

    for url in all_urls:
        print(f"\nChecking: {url}")

        # Try Selenium first for dynamic content
        try:
            pdf_links = extract_pdfs_with_selenium(url)
            for text, pdf_url in pdf_links:
                if pdf_url not in all_pdf_links:
                    all_pdf_links[pdf_url] = text
        except Exception as e:
            print(f"  Selenium failed: {e}, trying HTML parsing...")
            # Fallback to HTML parsing
            pdf_links = extract_pdfs_from_html(url)
            for text, pdf_url in pdf_links:
                if pdf_url not in all_pdf_links:
                    all_pdf_links[pdf_url] = text

        time.sleep(1)  # Be polite to the server

    if not all_pdf_links:
        print("\nNo PDF links found.")
        return

    print("\n" + "="*80)
    print(f"Step 2: Found {len(all_pdf_links)} unique PDFs to download")
    print("="*80)

    # Check existing files
    existing_files = set(os.listdir(target_dir))

    # Download each PDF
    downloaded_count = 0
    skipped_count = 0
    failed_count = 0

    for i, (pdf_url, text) in enumerate(all_pdf_links.items(), 1):
        print(f"\n[{i}/{len(all_pdf_links)}] {text[:80]}")
        print(f"  URL: {pdf_url}")

        # Generate filename
        filename = sanitize_filename(text, pdf_url)

        # Check if already exists
        if filename in existing_files:
            print(f"  [SKIP] Already exists: {filename}")
            skipped_count += 1
            continue

        # Make filename unique if needed
        save_path = os.path.join(target_dir, filename)
        if os.path.exists(save_path):
            base, ext = os.path.splitext(filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{base}_{timestamp}{ext}"
            save_path = os.path.join(target_dir, filename)

        # Download
        if download_pdf(pdf_url, save_path):
            downloaded_count += 1
        else:
            failed_count += 1

        # Small delay between downloads
        time.sleep(0.5)

    print("\n" + "="*80)
    print("Download Summary")
    print("="*80)
    print(f"  Successfully downloaded: {downloaded_count}")
    print(f"  Skipped (already exist): {skipped_count}")
    print(f"  Failed downloads: {failed_count}")
    print(f"  Total PDFs in directory: {len(os.listdir(target_dir))}")
    print(f"\nFiles saved to: {target_dir}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDownload interrupted by user.")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")