"""
Kabutan PDF Downloader for Company 3174 (ハピネス・アンド・ディ)
Downloads all PDFs from the finance page to specified directory
"""

import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime

def setup_driver():
    """Setup Chrome driver with download preferences"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Set download directory
    download_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3174_ハピネス・アンド・ディ\6000_会社IR開示資料\2000_決算短信"

    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1
    }
    chrome_options.add_experimental_option("prefs", prefs)

    driver = webdriver.Chrome(options=chrome_options)
    return driver, download_dir

def get_pdf_links(driver, url):
    """Get all PDF links from the Kabutan finance page"""
    print(f"Accessing {url}")
    driver.get(url)
    time.sleep(5)  # Wait for page to load

    # Get page source
    soup = BeautifulSoup(driver.page_source, 'html.parser')

    pdf_links = []

    # Find all links that point to PDFs
    # Kabutan typically has PDF links in various sections
    all_links = soup.find_all('a', href=True)

    for link in all_links:
        href = link['href']
        # Check if it's a PDF link
        if '.pdf' in href.lower() or 'pdf' in href.lower():
            full_url = urljoin(url, href)
            link_text = link.get_text(strip=True)
            pdf_links.append({
                'url': full_url,
                'text': link_text
            })

    # Also check for links that might redirect to PDFs (common in financial sites)
    # Look for specific patterns in Kabutan's IR disclosure links
    ir_sections = soup.find_all(['div', 'td'], class_=re.compile('ir|disclosure|finance|report', re.I))

    for section in ir_sections:
        section_links = section.find_all('a', href=True)
        for link in section_links:
            href = link['href']
            if 'tdnet' in href or 'disclosure' in href or 'ir' in href.lower():
                full_url = urljoin(url, href)
                link_text = link.get_text(strip=True)
                if {'url': full_url, 'text': link_text} not in pdf_links:
                    pdf_links.append({
                        'url': full_url,
                        'text': link_text
                    })

    return pdf_links

def download_pdf(url, download_dir, filename=None):
    """Download a PDF file"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

        response = requests.get(url, headers=headers, stream=True, timeout=30)
        response.raise_for_status()

        # Determine filename
        if not filename:
            if 'Content-Disposition' in response.headers:
                content_disp = response.headers['Content-Disposition']
                filename_match = re.findall('filename="?([^"]+)"?', content_disp)
                if filename_match:
                    filename = filename_match[0]

            if not filename:
                # Extract from URL
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path)

            if not filename or not filename.endswith('.pdf'):
                # Generate filename based on timestamp
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'document_{timestamp}.pdf'

        # Ensure filename is safe for Windows
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)

        filepath = os.path.join(download_dir, filename)

        # Write file
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"Downloaded: {filename}")
        return True

    except Exception as e:
        print(f"Error downloading {url}: {str(e)}")
        return False

def main():
    """Main function to download all PDFs"""
    url = "https://kabutan.jp/stock/finance?code=3174"

    # Create download directory if it doesn't exist
    download_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3174_ハピネス・アンド・ディ\6000_会社IR開示資料\2000_決算短信"
    os.makedirs(download_dir, exist_ok=True)

    # Setup driver
    driver, _ = setup_driver()

    try:
        # Get PDF links
        print("Searching for PDF links...")
        pdf_links = get_pdf_links(driver, url)

        if not pdf_links:
            print("No direct PDF links found. Checking for disclosure documents...")

            # Try to click on specific tabs or sections that might contain PDFs
            try:
                # Look for IR/disclosure tabs
                ir_tabs = driver.find_elements(By.XPATH, "//a[contains(text(), '開示') or contains(text(), 'IR') or contains(text(), '決算')]")
                for tab in ir_tabs:
                    try:
                        tab.click()
                        time.sleep(3)
                        soup = BeautifulSoup(driver.page_source, 'html.parser')
                        # Re-scan for PDF links
                        new_links = get_pdf_links(driver, driver.current_url)
                        pdf_links.extend(new_links)
                    except:
                        pass
            except:
                pass

        print(f"Found {len(pdf_links)} potential PDF links")

        # Download each PDF
        downloaded_count = 0
        for i, pdf_info in enumerate(pdf_links, 1):
            print(f"\nDownloading {i}/{len(pdf_links)}: {pdf_info['text'][:50]}...")

            # Try direct download first
            success = download_pdf(pdf_info['url'], download_dir)

            if not success:
                # Try using Selenium to navigate and download
                try:
                    driver.get(pdf_info['url'])
                    time.sleep(3)

                    # Check if we got redirected to a PDF
                    current_url = driver.current_url
                    if '.pdf' in current_url.lower():
                        success = download_pdf(current_url, download_dir)
                except:
                    pass

            if success:
                downloaded_count += 1

            # Small delay between downloads
            time.sleep(1)

        print(f"\n{'='*50}")
        print(f"Download complete!")
        print(f"Successfully downloaded {downloaded_count} out of {len(pdf_links)} files")
        print(f"Files saved to: {download_dir}")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()