"""
Download all PDFs from Starseeds IR using Selenium
This script handles dynamic content and JavaScript-loaded elements
"""

import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime
import re
from urllib.parse import urljoin, urlparse

def setup_driver():
    """Setup Chrome driver"""
    chrome_options = Options()
    # Run in visible mode to see what's happening
    # chrome_options.add_argument('--headless')  # Comment out for debugging
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

    driver = webdriver.Chrome(options=chrome_options)
    return driver

def download_pdf(url, save_path):
    """Download PDF file"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://starseeds.co.jp/'
        }

        response = requests.get(url, headers=headers, timeout=60, stream=True)
        response.raise_for_status()

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        file_size = os.path.getsize(save_path)
        print(f"    [OK] Downloaded: {os.path.basename(save_path)} ({file_size:,} bytes)")
        return True
    except Exception as e:
        print(f"    [ERROR] Failed: {str(e)[:100]}")
        return False

def extract_date(text):
    """Extract date from text"""
    patterns = [
        r'(\d{4})[年\.](\d{1,2})[月\.](\d{1,2})',
        r'(\d{4})/(\d{1,2})/(\d{1,2})',
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return f"{match.group(1)}{match.group(2).zfill(2)}{match.group(3).zfill(2)}"
    return ""

def safe_filename(text, url=""):
    """Create safe filename from text"""
    # Remove special chars
    safe = re.sub(r'[<>:"/\\|?*\[\]()]', '', text)
    safe = re.sub(r'\s+', '_', safe).strip('_')

    # Limit length
    if len(safe) > 100:
        safe = safe[:100]

    if not safe:
        safe = os.path.basename(urlparse(url).path).replace('.pdf', '')
        if not safe:
            safe = f"starseeds_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    if not safe.endswith('.pdf'):
        safe += '.pdf'

    return safe

def get_pdfs_from_page(driver, url):
    """Extract all PDF links from a page using Selenium"""
    pdfs = []

    try:
        print(f"\n  Loading: {url}")
        driver.get(url)

        # Wait for page to load
        time.sleep(3)

        # Scroll down to load any lazy-loaded content
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        # Method 1: Find all links ending with .pdf
        pdf_links = driver.find_elements(By.XPATH, "//a[contains(@href, '.pdf')]")
        print(f"    Found {len(pdf_links)} direct PDF links")

        for link in pdf_links:
            try:
                href = link.get_attribute('href')
                if not href:
                    continue

                # Get text from link or parent elements
                text = link.text or link.get_attribute('title') or ''

                # If no text, try parent element
                if not text:
                    parent = link.find_element(By.XPATH, '..')
                    text = parent.text

                # If still no text, try grandparent
                if not text or len(text) < 5:
                    try:
                        grandparent = link.find_element(By.XPATH, '../..')
                        text = grandparent.text
                    except:
                        pass

                # Clean up text
                text = text.replace('\n', ' ').strip()
                if len(text) > 200:
                    text = text[:200]

                pdfs.append({
                    'url': href,
                    'text': text,
                    'date': extract_date(text)
                })
            except Exception as e:
                print(f"    Error processing link: {e}")
                continue

        # Method 2: Find PDF badges/buttons and their links
        pdf_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'PDF') or contains(text(), 'pdf')]")
        print(f"    Found {len(pdf_elements)} PDF text elements")

        for elem in pdf_elements:
            try:
                # Check if this element or parent is a link
                if elem.tag_name == 'a':
                    href = elem.get_attribute('href')
                else:
                    # Try to find parent link
                    parent_link = elem.find_element(By.XPATH, './ancestor::a[1]')
                    href = parent_link.get_attribute('href')

                if href and href not in [p['url'] for p in pdfs]:
                    # Get surrounding text
                    container = elem.find_element(By.XPATH, './ancestor::*[contains(@class, "item") or contains(@class, "entry") or contains(@class, "post") or contains(@class, "news")][1]')
                    text = container.text if container else elem.text

                    text = text.replace('\n', ' ').strip()[:200]

                    pdfs.append({
                        'url': href,
                        'text': text,
                        'date': extract_date(text)
                    })
            except:
                continue

        # Method 3: Look for common IR disclosure patterns
        # Find elements with file size indicators (e.g., "（114KB）")
        size_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'KB)') or contains(text(), 'MB)')]")
        print(f"    Found {len(size_elements)} elements with file sizes")

        for elem in size_elements:
            try:
                # Find the nearest link
                parent = elem.find_element(By.XPATH, './ancestor::*[.//a][1]')
                link = parent.find_element(By.TAG_NAME, 'a')
                href = link.get_attribute('href')

                if href and href not in [p['url'] for p in pdfs]:
                    text = parent.text.replace('\n', ' ').strip()[:200]

                    pdfs.append({
                        'url': href,
                        'text': text,
                        'date': extract_date(text)
                    })
            except:
                continue

        print(f"    Total PDFs found on this page: {len(pdfs)}")

    except Exception as e:
        print(f"    Page error: {e}")

    return pdfs

def main():
    target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3083_スターシーズ\data\pdf\web-ir"
    os.makedirs(target_dir, exist_ok=True)

    print("="*80)
    print("Starseeds IR PDF Downloader with Selenium")
    print("="*80)
    print(f"Target: {target_dir}\n")

    driver = None
    try:
        driver = setup_driver()

        all_pdfs = {}

        # Check main IR news pages
        base_url = "https://starseeds.co.jp/ir-news/"

        # Check first 10 pages or until we find no more PDFs
        for page_num in range(1, 11):
            if page_num == 1:
                url = base_url
            else:
                url = f"{base_url}page/{page_num}/"

            print(f"\nPage {page_num}:")
            page_pdfs = get_pdfs_from_page(driver, url)

            if not page_pdfs:
                print("  No PDFs found, checking one more page...")
                if page_num > 1:
                    # Check one more page to be sure
                    next_url = f"{base_url}page/{page_num + 1}/"
                    next_pdfs = get_pdfs_from_page(driver, next_url)
                    if not next_pdfs:
                        break
                    page_pdfs = next_pdfs

            # Add to collection
            for pdf in page_pdfs:
                if pdf['url'] not in all_pdfs:
                    all_pdfs[pdf['url']] = pdf

        # Also check other IR pages
        other_pages = [
            "https://starseeds.co.jp/ir/",
            "https://starseeds.co.jp/ir-library/",
            "https://starseeds.co.jp/ir-disclosure-documents/",
            "https://starseeds.co.jp/ir-financial-results/"
        ]

        for url in other_pages:
            print(f"\nChecking: {url}")
            page_pdfs = get_pdfs_from_page(driver, url)
            for pdf in page_pdfs:
                if pdf['url'] not in all_pdfs:
                    all_pdfs[pdf['url']] = pdf

        print(f"\n{'='*80}")
        print(f"Found {len(all_pdfs)} unique PDFs total")
        print("="*80)

        if not all_pdfs:
            print("\nNo PDFs found. Please check the website manually.")
            return

        # Download all PDFs
        existing = set(os.listdir(target_dir))
        downloaded = 0
        skipped = 0
        failed = 0

        for i, (url, info) in enumerate(all_pdfs.items(), 1):
            print(f"\n[{i}/{len(all_pdfs)}] {info['text'][:80]}...")
            print(f"  URL: {url}")

            # Create filename
            date = info['date']
            text = info['text']

            if date:
                filename = f"{date}_{safe_filename(text, url)}"
            else:
                filename = safe_filename(text, url)

            # Check if exists
            if any(date in f and any(w in f for w in text.split()[:3] if len(w) > 2) for f in existing):
                print("  [SKIP] Similar file exists")
                skipped += 1
                continue

            # Make unique
            save_path = os.path.join(target_dir, filename)
            if os.path.exists(save_path):
                base, ext = os.path.splitext(filename)
                for n in range(1, 100):
                    filename = f"{base}_{n}{ext}"
                    save_path = os.path.join(target_dir, filename)
                    if not os.path.exists(save_path):
                        break

            # Download
            if download_pdf(url, save_path):
                downloaded += 1
            else:
                failed += 1

            time.sleep(1)

        print(f"\n{'='*80}")
        print("COMPLETE")
        print("="*80)
        print(f"  Downloaded: {downloaded}")
        print(f"  Skipped: {skipped}")
        print(f"  Failed: {failed}")
        print(f"  Total files: {len(os.listdir(target_dir))}")

    except Exception as e:
        print(f"\nError: {e}")
    finally:
        if driver:
            driver.quit()
            print("\nBrowser closed")

if __name__ == "__main__":
    main()