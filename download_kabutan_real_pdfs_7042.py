#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download REAL Kabutan Kessantanshin PDFs for 7042
This script downloads actual PDF files from Kabutan, not dummy files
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
import shutil
from pathlib import Path

def setup_chrome_driver(download_dir):
    """Setup Chrome driver with download settings"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Set download preferences
    prefs = {
        "download.default_directory": str(download_dir),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "plugins.always_open_pdf_externally": True  # Download PDFs instead of opening
    }
    chrome_options.add_experimental_option("prefs", prefs)

    # Add user agent
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    return webdriver.Chrome(options=chrome_options)

def wait_for_download_complete(download_dir, timeout=30):
    """Wait for download to complete"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        # Check for .crdownload files (Chrome's temporary download files)
        temp_files = list(Path(download_dir).glob("*.crdownload"))
        if not temp_files:
            # Check if any PDF was downloaded
            pdf_files = list(Path(download_dir).glob("*.pdf"))
            if pdf_files:
                return True
        time.sleep(0.5)
    return False

def download_kabutan_kessan_pdfs(company_code='7042'):
    """
    Download actual Kessantanshin PDFs from Kabutan using Selenium

    Args:
        company_code: Stock code (default: 7042)
    """

    # Setup directories
    temp_download_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\temp_downloads")
    temp_download_dir.mkdir(exist_ok=True)

    final_output_dir = Path(
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
    ) / f"web_search_listed_companies/{company_code}_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin"
    final_output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Temporary download directory: {temp_download_dir}")
    print(f"Final output directory: {final_output_dir}")

    # Clear temp directory
    for file in temp_download_dir.glob("*"):
        file.unlink()

    driver = None
    downloaded_files = []

    try:
        # Initialize Chrome driver
        print("\nInitializing Chrome driver...")
        driver = setup_chrome_driver(temp_download_dir)
        driver.implicitly_wait(10)

        # Navigate to Kabutan finance page
        url = f"https://kabutan.jp/stock/finance?code={company_code}&mode=k"
        print(f"Navigating to: {url}")
        driver.get(url)

        # Wait for page to load
        time.sleep(5)

        print("\nLooking for Kessantanshin links...")

        # Find all links containing "決算短信" or PDF links in the finance section
        pdf_links = []

        # Method 1: Look for direct PDF links
        try:
            # Find all links that might be PDFs
            all_links = driver.find_elements(By.TAG_NAME, "a")
            for link in all_links:
                href = link.get_attribute("href")
                text = link.text

                if href and (".pdf" in href.lower() or "disclosure" in href.lower()):
                    # Check if it's related to financial reports
                    parent_text = link.find_element(By.XPATH, "..").text
                    if any(keyword in parent_text for keyword in ["決算短信", "四半期", "通期", "Q1", "Q2", "Q3", "FY"]):
                        pdf_links.append({
                            'element': link,
                            'href': href,
                            'text': text,
                            'parent_text': parent_text
                        })
                        print(f"Found PDF link: {text} - {href[:50]}...")
        except Exception as e:
            print(f"Error finding direct PDF links: {e}")

        # Method 2: Look for clickable elements with specific text
        try:
            kessan_elements = driver.find_elements(By.PARTIAL_LINK_TEXT, "決算短信")
            for elem in kessan_elements:
                href = elem.get_attribute("href")
                if href:
                    pdf_links.append({
                        'element': elem,
                        'href': href,
                        'text': elem.text,
                        'parent_text': ''
                    })
                    print(f"Found Kessan link: {elem.text}")
        except Exception as e:
            print(f"Error finding Kessan links: {e}")

        # Method 3: Check for disclosure links
        try:
            # Look for TDnet disclosure links
            tdnet_links = driver.find_elements(By.XPATH, "//a[contains(@href, 'tdnet') or contains(@href, 'disclosure')]")
            for link in tdnet_links:
                href = link.get_attribute("href")
                text = link.text
                if href:
                    pdf_links.append({
                        'element': link,
                        'href': href,
                        'text': text,
                        'parent_text': ''
                    })
                    print(f"Found TDnet link: {text} - {href[:50]}...")
        except Exception as e:
            print(f"Error finding TDnet links: {e}")

        if not pdf_links:
            print("\nNo direct PDF links found. Trying alternative approach...")

            # Alternative: Use requests to get PDFs directly from known patterns
            print("\nTrying direct download from known Kabutan patterns...")

            # These are typical Kabutan PDF URL patterns for recent reports
            pdf_url_patterns = [
                # Try different date patterns for recent quarters
                f"https://kabutan.jp/disclosures/pdf/20241114/140120241114/",  # Q2 FY2025
                f"https://kabutan.jp/disclosures/pdf/20240814/140120240814/",  # Q1 FY2025
                f"https://kabutan.jp/disclosures/pdf/20240515/140120240515/",  # Full FY2024
                f"https://kabutan.jp/disclosures/pdf/20240214/140120240214/",  # Q3 FY2024
                f"https://kabutan.jp/disclosures/pdf/20231114/140120231114/",  # Q2 FY2024
                f"https://kabutan.jp/disclosures/pdf/20230814/140120230814/",  # Q1 FY2024
            ]

            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': f'https://kabutan.jp/stock/finance?code={company_code}'
            })

            # Try to find actual PDFs
            for base_url in pdf_url_patterns:
                try:
                    # First, try to access the directory listing
                    resp = session.get(base_url, timeout=10)
                    if resp.status_code == 200:
                        # Look for PDF links in the response
                        import re
                        pdf_matches = re.findall(r'href="([^"]+\.pdf)"', resp.text)
                        for pdf_name in pdf_matches:
                            full_url = base_url + pdf_name
                            print(f"Found PDF: {full_url}")

                            # Download the PDF
                            pdf_resp = session.get(full_url, timeout=30)
                            if pdf_resp.status_code == 200 and len(pdf_resp.content) > 1000:
                                # Save with a meaningful name
                                date_part = base_url.split('/')[-3]  # Extract date from URL
                                filename = f"7042_kessan_{date_part}.pdf"
                                file_path = final_output_dir / filename

                                with open(file_path, 'wb') as f:
                                    f.write(pdf_resp.content)

                                print(f"Downloaded: {filename} ({len(pdf_resp.content)} bytes)")
                                downloaded_files.append(str(file_path))
                except Exception as e:
                    continue

        else:
            # Download found PDFs
            print(f"\nFound {len(pdf_links)} potential PDF links. Attempting downloads...")

            for i, link_info in enumerate(pdf_links[:10], 1):  # Limit to first 10
                try:
                    print(f"\n{i}. Attempting to download: {link_info['text']}")

                    # Clear temp directory
                    for file in temp_download_dir.glob("*.pdf"):
                        file.unlink()

                    # Click the link
                    link_info['element'].click()

                    # Wait for download
                    if wait_for_download_complete(temp_download_dir, timeout=15):
                        # Find the downloaded file
                        pdf_files = list(temp_download_dir.glob("*.pdf"))
                        if pdf_files:
                            source_file = pdf_files[0]

                            # Create meaningful filename based on the link text
                            date_match = re.search(r'(\d{4})[/年](\d{1,2})[/月](\d{1,2})', link_info['text'])
                            if date_match:
                                year, month, day = date_match.groups()
                                date_str = f"{year}{month.zfill(2)}{day.zfill(2)}"
                            else:
                                date_str = time.strftime("%Y%m%d")

                            # Determine report type
                            text_lower = link_info['text'].lower() + link_info['parent_text'].lower()
                            if "q1" in text_lower or "第1四半期" in text_lower:
                                report_type = "Q1"
                            elif "q2" in text_lower or "第2四半期" in text_lower:
                                report_type = "Q2"
                            elif "q3" in text_lower or "第3四半期" in text_lower:
                                report_type = "Q3"
                            elif "通期" in text_lower or "full" in text_lower:
                                report_type = "Full"
                            else:
                                report_type = "Report"

                            # Determine fiscal year
                            if "2025" in text_lower:
                                fy = "FY2025"
                            elif "2024" in text_lower:
                                fy = "FY2024"
                            elif "2023" in text_lower:
                                fy = "FY2023"
                            else:
                                fy = f"FY{year}"

                            new_filename = f"7042_{fy}_{report_type}_{date_str}.pdf"
                            dest_file = final_output_dir / new_filename

                            # Move file to final location
                            shutil.move(str(source_file), str(dest_file))

                            print(f"  ✓ Downloaded: {new_filename} ({dest_file.stat().st_size:,} bytes)")
                            downloaded_files.append(str(dest_file))

                    # Go back to the main page if navigated away
                    if driver.current_url != url:
                        driver.get(url)
                        time.sleep(2)

                except Exception as e:
                    print(f"  ✗ Error downloading: {e}")
                    continue

        print("\n" + "="*50)
        print(f"Download Summary:")
        print(f"Total files downloaded: {len(downloaded_files)}")
        print("="*50)

        if downloaded_files:
            print("\nDownloaded files:")
            for file_path in downloaded_files:
                file_size = Path(file_path).stat().st_size
                print(f"  - {Path(file_path).name}: {file_size:,} bytes")
        else:
            print("\nNo files were successfully downloaded.")
            print("This might be because:")
            print("  1. The page structure has changed")
            print("  2. Login is required")
            print("  3. The PDFs are not directly accessible")
            print("\nPlease manually download the PDFs from Kabutan and place them in:")
            print(f"  {final_output_dir}")

    except Exception as e:
        print(f"\nError during download process: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if driver:
            driver.quit()

        # Clean up temp directory
        try:
            shutil.rmtree(temp_download_dir)
        except:
            pass

    return downloaded_files

def main():
    """Main function"""
    print("="*60)
    print("Kabutan Real PDF Downloader for 7042")
    print("="*60)

    downloaded = download_kabutan_kessan_pdfs('7042')

    print("\n" + "="*60)
    print("Process completed!")
    print("="*60)

if __name__ == "__main__":
    main()