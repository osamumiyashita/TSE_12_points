"""
Kabutan Financial Report PDF Downloader for Company 9252 (ラストワンマイル)
Downloads all 決算短信 (financial reports) from Kabutan.jp
Author: Claude
Date: 2025-12-08
"""

import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import json
from webdriver_manager.chrome import ChromeDriverManager

class KabutanPDFDownloader:
    """
    A class to download financial reports from Kabutan.jp
    """

    def __init__(self, company_code, download_dir=None, cookies_string=None):
        """
        Initialize the downloader

        Args:
            company_code (str): The 4-digit company code (e.g., '9252')
            download_dir (str): Directory to save PDFs (optional)
            cookies_string (str): Cookie string from browser (optional)
        """
        self.company_code = company_code
        self.base_url = f"https://kabutan.jp/stock/finance?code={company_code}"

        if download_dir:
            self.download_dir = download_dir
        else:
            self.download_dir = os.path.join(os.getcwd(), f"kabutan_pdfs_{company_code}")

        self.cookies_string = cookies_string
        self.driver = None

        # Create download directory
        os.makedirs(self.download_dir, exist_ok=True)

    def parse_cookie_string(self, cookie_string):
        """Parse cookie string from browser into dictionary"""
        cookies = {}
        if not cookie_string:
            return cookies

        # Split by semicolon and parse each cookie
        for cookie in cookie_string.split(';'):
            cookie = cookie.strip()
            if '=' in cookie:
                key, value = cookie.split('=', 1)
                cookies[key.strip()] = value.strip()

        return cookies

    def setup_driver(self):
        """Setup Chrome driver with proper configuration"""
        chrome_options = Options()

        # Basic options for stability
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Run in headless mode for better performance
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--disable-gpu')

        # Window size
        chrome_options.add_argument('--window-size=1920,1080')

        # Download preferences
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True,
            "profile.default_content_setting_values.automatic_downloads": 1,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # Create driver with webdriver-manager
        print("Setting up Chrome WebDriver...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        print("Chrome WebDriver initialized successfully")

        # Add stealth script
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        # Load cookies if provided
        if self.cookies_string:
            self.load_cookies()

        return self.driver

    def load_cookies(self):
        """Load Kabutan cookies for authenticated access"""
        # Navigate to the site first
        self.driver.get("https://kabutan.jp")
        time.sleep(2)

        # Parse cookie string
        cookie_dict = self.parse_cookie_string(self.cookies_string)

        # Add each cookie
        for name, value in cookie_dict.items():
            try:
                # Try to add cookie with domain .kabutan.jp
                self.driver.add_cookie({
                    'name': name,
                    'value': value,
                    'domain': '.kabutan.jp'
                })
            except:
                try:
                    # Try without leading dot
                    self.driver.add_cookie({
                        'name': name,
                        'value': value,
                        'domain': 'kabutan.jp'
                    })
                except Exception as e:
                    print(f"Warning: Could not add cookie {name}: {str(e)}")

        print(f"Loaded {len(cookie_dict)} cookies")

    def extract_pdf_links(self):
        """Extract all PDF links from the finance page"""
        pdf_links = []

        # Navigate to finance page
        print(f"Accessing: {self.base_url}")
        self.driver.get(self.base_url)
        time.sleep(5)

        # Parse the page
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')

        # Find all tables
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables on the page")

        # Search for date links in financial tables
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                links = row.find_all('a', href=True)
                for link in links:
                    href = link['href']
                    text = link.get_text(strip=True)

                    # Check for date format links (YY/MM/DD or YYYY/MM/DD)
                    if re.match(r'\d{2,4}/\d{2}/\d{2}', text):
                        full_url = urljoin(self.driver.current_url, href)
                        pdf_links.append({
                            'url': full_url,
                            'date': text,
                            'type': 'financial_report'
                        })
                        print(f"Found financial report: {text}")

        # Remove duplicates
        unique_links = []
        seen_dates = set()
        for link in pdf_links:
            if link['date'] not in seen_dates:
                unique_links.append(link)
                seen_dates.add(link['date'])

        return unique_links

    def follow_link_to_pdf(self, link_info):
        """Follow a link and get the actual PDF URL"""
        try:
            print(f"Following link dated: {link_info['date']}")
            self.driver.get(link_info['url'])
            time.sleep(3)

            current_url = self.driver.current_url

            # Check if redirected to TDnet
            if 'tdnet.info' in current_url or 'tdnet-pdf' in current_url:
                print("Found TDnet PDF link")

                # Parse for PDF links
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                pdf_links = soup.find_all('a', href=re.compile(r'\.pdf', re.I))

                if pdf_links:
                    pdf_url = urljoin(current_url, pdf_links[0]['href'])
                    return pdf_url

                # Check for iframe/embed PDFs
                iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    src = iframe.get_attribute('src')
                    if src and '.pdf' in src.lower():
                        return urljoin(current_url, src)

            # Check if current URL is a PDF
            if '.pdf' in current_url.lower():
                return current_url

            # Final attempt to find PDF links on page
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            pdf_links = soup.find_all('a', href=re.compile(r'\.pdf', re.I))
            if pdf_links:
                return urljoin(current_url, pdf_links[0]['href'])

        except Exception as e:
            print(f"Error following link: {str(e)}")

        return None

    def download_pdf(self, url, date_str):
        """Download a PDF file"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/pdf,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive'
            }

            # Add cookies to headers if available
            if self.cookies_string:
                headers['Cookie'] = self.cookies_string

            response = requests.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
            response.raise_for_status()

            # Generate filename
            date_clean = date_str.replace('/', '-')
            filename = f"{self.company_code}_kessan_{date_clean}.pdf"
            filepath = os.path.join(self.download_dir, filename)

            # Write file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            file_size = os.path.getsize(filepath)
            print(f"[OK] Downloaded: {filename} ({file_size:,} bytes)")
            return True

        except Exception as e:
            print(f"[ERROR] Error downloading: {str(e)}")
            return False

    def download_all_reports(self):
        """Main method to download all financial reports"""
        try:
            # Setup driver
            self.setup_driver()

            # Extract PDF links
            print("\n" + "="*60)
            print(f"Extracting financial reports for company {self.company_code}...")
            pdf_links = self.extract_pdf_links()

            if not pdf_links:
                print("No financial reports found")
                return

            print(f"\nFound {len(pdf_links)} financial reports to download")

            # Download each PDF
            downloaded_count = 0
            failed_downloads = []

            for i, link_info in enumerate(pdf_links, 1):
                print(f"\n[{i}/{len(pdf_links)}] Processing {link_info['date']}...")

                # Get PDF URL
                pdf_url = self.follow_link_to_pdf(link_info)

                if pdf_url:
                    print(f"PDF URL: {pdf_url[:80]}...")
                    if self.download_pdf(pdf_url, link_info['date']):
                        downloaded_count += 1
                    else:
                        failed_downloads.append(link_info['date'])
                else:
                    print(f"Could not find PDF URL")
                    failed_downloads.append(link_info['date'])

                # Return to finance page for next link
                self.driver.get(self.base_url)
                time.sleep(2)

            # Summary
            print("\n" + "="*60)
            print("Download Summary:")
            print(f"[OK] Successfully downloaded: {downloaded_count}/{len(pdf_links)} files")
            if failed_downloads:
                print(f"[FAIL] Failed downloads: {', '.join(failed_downloads)}")
            print(f"Files saved to: {self.download_dir}")
            print("="*60)

        except Exception as e:
            print(f"Error in download process: {str(e)}")
            import traceback
            traceback.print_exc()

        finally:
            if self.driver:
                self.driver.quit()

def main():
    """Main execution function"""
    # Configuration
    COMPANY_CODE = "9252"  # ラストワンマイル
    DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\9252_ラストワンマイル\data\kabutan_kessantanshin"

    # Cookie string from browser (copy(document.cookie) in DevTools Console)
    COOKIES_STRING = "kensaku_stock_url=; _gcl_au=1.1.1967896814.1765143985; SIT-e90c9ba9-b7f1-4c7f-a705-76d4af95a310=%7B%22data%22%3A%22H4sIAAAAAAAAA6tWyknMS1eyUspKjPcKUNJRKihNik8sUbIyNDczNDQ0NrU0szQ311EqSy0CKjLUMwAqSUxOhikxNTQxtrQwrQUA%2Feuf0kcAAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; __gads=ID=f8363b5d0f138027:T=1765143985:RT=1765143985:S=ALNI_MZVyDC8VLdmNMMh9WjXHUgQECUHig; __gpi=UID=000011c5061801ab:T=1765143985:RT=1765143985:S=ALNI_MZ46gaH8unCabtVhMg7XP9o3TWJNQ; __eoi=ID=d7074bf21b7c09b4:T=1765143985:RT=1765143985:S=AA-Afja-77nq662mxjBq_KuFR2eL; cookie_consent_data=%7B%22consent_id%22%3A%22CST-133640d6-3c96-4ee8-9102-ad9ed4090855%22%2C%22data%22%3A%22H4sIAAAAAAAAA3VQyW6DMBD9lzmDhBWIMTeaU3NJlfaGImvwEjm1AOGhi6r%2Be02IWqS2x3mb3psPCI6MdBoqeLx%2FSo3IlGhRpC23LM0VtynyrEj5VudoRYEblkECl2mU5o0kElSMbwuWb0RZLPg1ay8Uy2alG6RGQqgaOBa2LHnE9g%2BQdJP3pwRU38kWQ2zQ2f4%2FEcrfuail8hhCxGrv67MJVzCe6L3E5VZIMhDSFGVNAzuW5bN5jk1YEo2v%2BB5qRe7FwCmJApHjWnAY6DDRQhmT%2FUXdNtzqr3%2FxXXXV76faHSttZKPdujGQ1C4M8rnt4oBd3wXT0dGcXSAzGg2fX0cnvWanAQAA%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; _im_vid=01KBXCFFCTG4F6QP81FQAD8MAZ; _ga=GA1.1.853440215.1765143986; met_session=1b28b02047c50e237c09f616466b42af9e78d214; _clck=1446v1n%5E2%5Eg1n%5E0%5E2167; _unv_id=_unv_id; FPLC=qddgQdxWl7Urduf5WvHx66i5noiiryUvzRVUYWKTnAHfP84xYSWTJk7K3p8nq4cJqX4Q6vpCS0Oo5KxtkWwqIzUEExpNVG0A%2FTkZpOpJYki2z3sGWtUyXvn0RFu5QA%3D%3D; _im_vid.1007135=01kbxcfgbk7gd4ne; _ga_QS6D4V0TQ9=GS2.1.s1765143985$o1$g1$t1765144155$j57$l0$h0; _ga_H7DJK5BYFD=GS2.1.s1765143985$o1$g1$t1765144155$j57$l0$h127374537; _clsk=553jqb%5E1765144156785%5E2%5E1%5Eh.clarity.ms%2Fcollect; _ga_T4WG70S1DQ=GS2.1.s1765143985$o1$g1$t1765144157$j55$l0$h572568731; __qca=I0-1132174642-1765144157163; _unv_aid=b9cbec019e3d0e74579dc18cea1477ef; cto_bundle=doWNuV95SHBSTURYQmVsUTBtVXpxWjJXY3B6RUczSTFES3NnVmhzY2FzcHJESVZHTHg1YkpQZ3ROYUI5SlklMkZOblR2dDZHbGM0a0dscm5Za0xUNVptUGtlYVpUV1hyd2xrNVFwVVhlZUllY2l0SWZOVlZMNiUyQlNuaEJ6a1BiRjhOUWtvcGRHa0ZheFZadmJPcXRkWiUyQk9ENGk3Q3clM0QlM0Q"

    print("="*60)
    print("Kabutan Financial Report Downloader")
    print(f"Company: {COMPANY_CODE} (ラストワンマイル)")
    print(f"Target Directory: {DOWNLOAD_DIR}")
    print("="*60)

    # Create downloader instance
    downloader = KabutanPDFDownloader(
        company_code=COMPANY_CODE,
        download_dir=DOWNLOAD_DIR,
        cookies_string=COOKIES_STRING
    )

    # Download all reports
    downloader.download_all_reports()

if __name__ == "__main__":
    main()
