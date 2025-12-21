"""
Improved Kabutan PDF Downloader for Company 3174 (ハピネス・アンド・ディ)
Downloads actual financial reports (決算短信) from Kabutan's IR disclosure page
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
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
import re
from datetime import datetime
import json

def setup_driver():
    """Setup Chrome driver with proper configuration"""
    chrome_options = Options()

    # Basic options
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Set window size
    chrome_options.add_argument('--window-size=1920,1080')

    # Download directory
    download_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3174_ハピネス・アンド・ディ\6000_会社IR開示資料\2000_決算短信"

    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
        "safebrowsing.enabled": True
    }
    chrome_options.add_experimental_option("prefs", prefs)

    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver, download_dir

def get_tdnet_links(driver, code="3174"):
    """Get links to TDnet disclosure documents"""
    tdnet_links = []

    # Navigate to Kabutan's disclosure page for the company
    disclosure_url = f"https://kabutan.jp/stock/news?code={code}&category=3"
    print(f"Navigating to disclosure page: {disclosure_url}")
    driver.get(disclosure_url)
    time.sleep(3)

    try:
        # Wait for the news/disclosure table to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "table.stock_news, div.news_list, table.md_table"))
        )
    except TimeoutException:
        print("Disclosure table not found, trying alternative approach...")

    # Parse the page
    soup = BeautifulSoup(driver.page_source, 'html.parser')

    # Look for TDnet links in various possible locations
    # Pattern 1: Direct TDnet links
    tdnet_pattern = re.compile(r'tdnet\.info|disclosure\.edinet-fsa\.go\.jp|pdf', re.I)

    # Find all links that might be disclosure documents
    all_links = soup.find_all('a', href=True)

    for link in all_links:
        href = link['href']
        text = link.get_text(strip=True)

        # Check if it's a TDnet or PDF link
        if tdnet_pattern.search(href):
            full_url = urljoin(driver.current_url, href)
            tdnet_links.append({
                'url': full_url,
                'text': text,
                'type': 'direct'
            })
        # Check for links containing 決算 (kessan) or 短信 (tanshin)
        elif '決算' in text or '短信' in text or '四半期' in text:
            full_url = urljoin(driver.current_url, href)
            tdnet_links.append({
                'url': full_url,
                'text': text,
                'type': 'kessan'
            })

    return tdnet_links

def navigate_to_tdnet_pdf(driver, url):
    """Navigate to TDnet and get the actual PDF URL"""
    try:
        print(f"Following link to: {url}")
        driver.get(url)
        time.sleep(3)

        # Check if we're on TDnet site
        if 'tdnet.info' in driver.current_url:
            # Look for PDF viewer or download link
            try:
                # Try to find PDF frame
                pdf_frame = driver.find_element(By.CSS_SELECTOR, "iframe[src*='.pdf'], embed[src*='.pdf']")
                pdf_url = pdf_frame.get_attribute('src')
                return pdf_url
            except NoSuchElementException:
                pass

            # Try to find download button
            try:
                download_btn = driver.find_element(By.CSS_SELECTOR, "a[href*='.pdf'], button[onclick*='download']")
                pdf_url = download_btn.get_attribute('href')
                if pdf_url:
                    return urljoin(driver.current_url, pdf_url)
            except NoSuchElementException:
                pass

            # Parse page for PDF links
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            pdf_links = soup.find_all('a', href=re.compile(r'\.pdf', re.I))
            if pdf_links:
                return urljoin(driver.current_url, pdf_links[0]['href'])

        # Check if current URL is already a PDF
        if '.pdf' in driver.current_url.lower():
            return driver.current_url

    except Exception as e:
        print(f"Error navigating to PDF: {str(e)}")

    return None

def download_pdf_with_requests(url, download_dir, filename=None):
    """Download PDF using requests library"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/pdf,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }

        # Create session for better cookie handling
        session = requests.Session()
        response = session.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
        response.raise_for_status()

        # Check if we got a PDF
        content_type = response.headers.get('Content-Type', '').lower()
        if 'pdf' not in content_type and len(response.content) < 1000:
            print(f"Response doesn't appear to be a PDF (Content-Type: {content_type})")
            return False

        # Generate filename if not provided
        if not filename:
            # Try to extract from Content-Disposition
            if 'Content-Disposition' in response.headers:
                content_disp = response.headers['Content-Disposition']
                filename_match = re.findall(r'filename[^;=\n]*=((["\']).*?\2|[^;\n]*)', content_disp)
                if filename_match:
                    filename = filename_match[0][0].strip('"\'')

            # Extract from URL if still no filename
            if not filename:
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path)

            # Generate timestamp-based filename if still none
            if not filename or not filename.endswith('.pdf'):
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'kessan_tanshin_{timestamp}.pdf'

        # Clean filename for Windows
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filepath = os.path.join(download_dir, filename)

        # Write file
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"Successfully downloaded: {filename}")
        return True

    except Exception as e:
        print(f"Error downloading PDF: {str(e)}")
        return False

def get_IR_library_pdfs(driver, code="3174"):
    """Access Kabutan's IR Library section for actual documents"""
    ir_pdfs = []

    # Try IR library URL pattern
    ir_url = f"https://kabutan.jp/stock/news?code={code}&category=3&page=1"
    print(f"\nChecking IR Library: {ir_url}")
    driver.get(ir_url)
    time.sleep(3)

    # Look for 決算短信 specifically
    soup = BeautifulSoup(driver.page_source, 'html.parser')

    # Find news items containing 決算短信
    kessan_items = soup.find_all(text=re.compile(r'決算短信|四半期決算|通期決算'))

    for item in kessan_items:
        parent = item.parent
        while parent and parent.name != 'tr':
            parent = parent.parent

        if parent:
            # Look for link in the same row
            link = parent.find('a', href=True)
            if link:
                href = link['href']
                text = parent.get_text(strip=True)

                # Check if it's a TDnet link
                if 'tdnet' in href or 'news' in href:
                    full_url = urljoin(driver.current_url, href)
                    ir_pdfs.append({
                        'url': full_url,
                        'text': text[:100],  # Truncate long text
                        'type': 'kessan_tanshin'
                    })

    return ir_pdfs

def main():
    """Main function to download financial reports"""

    # Create download directory if it doesn't exist
    download_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3174_ハピネス・アンド・ディ\6000_会社IR開示資料\2000_決算短信"
    os.makedirs(download_dir, exist_ok=True)

    # Setup driver
    driver, _ = setup_driver()

    try:
        # Step 1: Get IR Library documents
        print("=" * 60)
        print("Step 1: Searching for 決算短信 in IR Library...")
        ir_pdfs = get_IR_library_pdfs(driver, "3174")
        print(f"Found {len(ir_pdfs)} potential 決算短信 documents")

        # Step 2: Get TDnet disclosure links
        print("\n" + "=" * 60)
        print("Step 2: Searching for TDnet disclosure documents...")
        tdnet_links = get_tdnet_links(driver, "3174")
        print(f"Found {len(tdnet_links)} potential disclosure links")

        # Combine all links
        all_links = ir_pdfs + tdnet_links

        # Remove duplicates based on URL
        unique_links = []
        seen_urls = set()
        for link in all_links:
            if link['url'] not in seen_urls:
                unique_links.append(link)
                seen_urls.add(link['url'])

        print(f"\nTotal unique documents to process: {len(unique_links)}")

        # Step 3: Process each link to get actual PDFs
        downloaded_count = 0
        for i, link_info in enumerate(unique_links, 1):
            print(f"\n[{i}/{len(unique_links)}] Processing: {link_info['text'][:50]}...")

            # Navigate to the link and try to get PDF
            pdf_url = navigate_to_tdnet_pdf(driver, link_info['url'])

            if pdf_url:
                # Generate meaningful filename
                text_clean = re.sub(r'[^\w\s-]', '', link_info['text'])[:50]
                filename = f"{text_clean.strip()}.pdf"

                # Download the PDF
                if download_pdf_with_requests(pdf_url, download_dir, filename):
                    downloaded_count += 1
            else:
                print(f"Could not find PDF URL for: {link_info['text'][:30]}...")

            # Small delay between downloads
            time.sleep(2)

        print("\n" + "=" * 60)
        print(f"Download Summary:")
        print(f"Successfully downloaded: {downloaded_count} files")
        print(f"Failed/Skipped: {len(unique_links) - downloaded_count} files")
        print(f"Files saved to: {download_dir}")
        print("=" * 60)

    except Exception as e:
        print(f"Error in main process: {str(e)}")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()