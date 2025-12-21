"""
Direct Kabutan Finance Page PDF Downloader
Accesses https://kabutan.jp/stock/finance?code=3174 and downloads all 決算短信 PDFs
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
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime

def setup_driver():
    """Setup Chrome driver with proper configuration"""
    chrome_options = Options()

    # Basic options
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Window size
    chrome_options.add_argument('--window-size=1920,1080')

    # Download directory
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
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver, download_dir

def extract_pdf_links_from_finance_page(driver):
    """Extract PDF links from the Kabutan finance page"""
    pdf_links = []

    # Wait for the page to load
    time.sleep(5)

    # Get the page source
    soup = BeautifulSoup(driver.page_source, 'html.parser')

    # Look for all tables on the finance page
    tables = soup.find_all('table')

    print(f"Found {len(tables)} tables on the page")

    # Search for links in the financial data tables
    # Kabutan typically has links to 決算短信 in the finance tables
    for table in tables:
        # Look for rows containing dates and financial data
        rows = table.find_all('tr')
        for row in rows:
            # Find all links in the row
            links = row.find_all('a', href=True)
            for link in links:
                href = link['href']
                text = link.get_text(strip=True)

                # Check if it's a date link that might lead to financial reports
                # Kabutan often uses date format like "24/10/15" or "2024/10/15"
                if re.match(r'\d{2,4}/\d{2}/\d{2}', text):
                    full_url = urljoin(driver.current_url, href)
                    pdf_links.append({
                        'url': full_url,
                        'date': text,
                        'type': 'financial_report'
                    })
                    print(f"Found financial report link: {text}")

    # Also look for any direct PDF links
    all_links = soup.find_all('a', href=True)
    for link in all_links:
        href = link['href']
        if '.pdf' in href.lower() or 'tdnet' in href.lower():
            full_url = urljoin(driver.current_url, href)
            text = link.get_text(strip=True)
            pdf_links.append({
                'url': full_url,
                'date': text,
                'type': 'direct_pdf'
            })
            print(f"Found direct PDF link: {text}")

    return pdf_links

def follow_link_to_pdf(driver, link_info):
    """Follow a link and extract the actual PDF URL"""
    try:
        print(f"Following link dated: {link_info['date']}")
        driver.get(link_info['url'])
        time.sleep(3)

        # Check if we're redirected to TDnet
        current_url = driver.current_url

        if 'tdnet.info' in current_url:
            print("Redirected to TDnet, looking for PDF...")

            # Wait for the page to load
            time.sleep(3)

            # Look for PDF viewer or download link
            soup = BeautifulSoup(driver.page_source, 'html.parser')

            # Find PDF links
            pdf_links = soup.find_all('a', href=re.compile(r'\.pdf', re.I))
            if pdf_links:
                pdf_url = urljoin(current_url, pdf_links[0]['href'])
                return pdf_url

            # Look for iframe with PDF
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                src = iframe.get_attribute('src')
                if src and '.pdf' in src.lower():
                    return urljoin(current_url, src)

            # Look for embedded PDF
            embeds = driver.find_elements(By.TAG_NAME, "embed")
            for embed in embeds:
                src = embed.get_attribute('src')
                if src and '.pdf' in src.lower():
                    return urljoin(current_url, src)

        # Check if current URL is a PDF
        if '.pdf' in current_url.lower():
            return current_url

        # Parse current page for PDF links
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        pdf_links = soup.find_all('a', href=re.compile(r'\.pdf', re.I))
        if pdf_links:
            return urljoin(current_url, pdf_links[0]['href'])

    except Exception as e:
        print(f"Error following link: {str(e)}")

    return None

def download_pdf(url, download_dir, date_str):
    """Download a PDF file"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/pdf,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8'
        }

        response = requests.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
        response.raise_for_status()

        # Generate filename based on date
        date_clean = date_str.replace('/', '-')
        filename = f"3174_kessan_{date_clean}.pdf"

        filepath = os.path.join(download_dir, filename)

        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"Downloaded: {filename}")
        return True

    except Exception as e:
        print(f"Error downloading PDF: {str(e)}")
        return False

def click_financial_links(driver):
    """Try clicking on the financial report links directly on the page"""
    clicked_links = []

    try:
        # Find all clickable date links in the financial tables
        date_links = driver.find_elements(By.XPATH, "//table//a[contains(text(), '/')]")

        print(f"Found {len(date_links)} date links to check")

        for i, link in enumerate(date_links):
            try:
                link_text = link.text.strip()
                if re.match(r'\d{2,4}/\d{2}/\d{2}', link_text):
                    print(f"Clicking on date link: {link_text}")

                    # Store the link info
                    href = link.get_attribute('href')
                    clicked_links.append({
                        'url': href,
                        'date': link_text,
                        'element': link
                    })

            except Exception as e:
                print(f"Error processing link {i}: {str(e)}")
                continue

    except Exception as e:
        print(f"Error finding clickable links: {str(e)}")

    return clicked_links

def main():
    """Main function"""

    # Create download directory
    download_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3174_ハピネス・アンド・ディ\6000_会社IR開示資料\2000_決算短信"
    os.makedirs(download_dir, exist_ok=True)

    # Setup driver
    driver, _ = setup_driver()

    try:
        # Navigate to the finance page
        url = "https://kabutan.jp/stock/finance?code=3174"
        print(f"Accessing: {url}")
        driver.get(url)

        # Wait for the page to load completely
        time.sleep(5)

        # Method 1: Extract PDF links from the page
        print("\n" + "="*60)
        print("Extracting financial report links...")
        pdf_links = extract_pdf_links_from_finance_page(driver)

        # Method 2: Also try to find clickable links
        clickable_links = click_financial_links(driver)

        # Combine all found links
        all_links = pdf_links + clickable_links

        # Remove duplicates
        unique_links = []
        seen_dates = set()
        for link in all_links:
            if link['date'] not in seen_dates:
                unique_links.append(link)
                seen_dates.add(link['date'])

        print(f"\nFound {len(unique_links)} unique financial reports to download")

        # Process each link
        downloaded_count = 0
        for i, link_info in enumerate(unique_links, 1):
            print(f"\n[{i}/{len(unique_links)}] Processing report from {link_info['date']}...")

            # Navigate to the link and get PDF URL
            pdf_url = follow_link_to_pdf(driver, link_info)

            if pdf_url:
                print(f"Found PDF URL: {pdf_url[:80]}...")
                if download_pdf(pdf_url, download_dir, link_info['date']):
                    downloaded_count += 1
            else:
                print(f"Could not find PDF for {link_info['date']}")

            # Return to finance page for next link
            driver.get(url)
            time.sleep(2)

        print("\n" + "="*60)
        print(f"Download Complete!")
        print(f"Successfully downloaded: {downloaded_count} files")
        print(f"Files saved to: {download_dir}")
        print("="*60)

    except Exception as e:
        print(f"Error: {str(e)}")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()