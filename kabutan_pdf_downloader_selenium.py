"""
Selenium-based Kabutan Kessantanshin PDF Downloader
Uses Selenium to navigate and download PDFs with proper naming convention
"""
import os
import time
import requests
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import re

class KabutanPDFDownloader:
    def __init__(self, company_code='7042', headless=True):
        self.company_code = company_code
        self.base_url = f"https://kabutan.jp/stock/finance?code={company_code}"
        self.output_dir = os.path.join(
            r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking",
            f"web_search_listed_companies\{company_code}_アクセスグループ・ホールディングス\data\pdf\kabutan_kessantanshin"
        )
        os.makedirs(self.output_dir, exist_ok=True)

        # Setup Chrome options
        self.chrome_options = Options()
        if headless:
            self.chrome_options.add_argument('--headless')
        self.chrome_options.add_argument('--no-sandbox')
        self.chrome_options.add_argument('--disable-dev-shm-usage')
        self.chrome_options.add_argument('--disable-gpu')
        self.chrome_options.add_argument('--window-size=1920,1080')

        # Set download preferences
        prefs = {
            "download.default_directory": self.output_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }
        self.chrome_options.add_experimental_option("prefs", prefs)

        self.driver = None

    def setup_driver(self):
        """Initialize the Chrome driver"""
        try:
            self.driver = webdriver.Chrome(options=self.chrome_options)
            print("✓ Chrome driver initialized successfully")
        except Exception as e:
            print(f"Error initializing Chrome driver: {e}")
            print("Please ensure ChromeDriver is installed and in PATH")
            return False
        return True

    def add_cookies(self):
        """Add cookies to the driver session"""
        cookies = {
            '_gcl_au': '1.1.1623498268.1765426874',
            '_ga': 'GA1.1.503017657.1765426875',
            '_im_vid': '01KC5T8J9BGHBJ55136Z827VX4',
            '_unv_aid': '6668117f-f5b4-4e9c-ab79-b9dca917a89b',
            'met_session': '2cfcc948ed12f9e87a4f39b84733122abbf51fa5',
            '_oboe_login': 'true',
            'disc': '1',
            'ajs_user_id': '14404'
        }

        for name, value in cookies.items():
            self.driver.add_cookie({'name': name, 'value': value})
        print("✓ Cookies added to session")

    def get_pdf_links(self):
        """Extract PDF links from the Kabutan page"""
        pdf_links = []

        try:
            # Navigate to the page
            print(f"Navigating to: {self.base_url}")
            self.driver.get(self.base_url)

            # Add cookies after navigating to the domain
            self.add_cookies()

            # Refresh to use cookies
            self.driver.refresh()
            time.sleep(3)  # Wait for page to load

            # Find all links with PDF references
            # Look for the kessantanshin section
            kessantanshin_section = None
            try:
                # Try to find the section with purple boxes (決算短信)
                kessantanshin_section = self.driver.find_element(
                    By.XPATH,
                    "//div[contains(@class, 'purple') or contains(text(), '決算短信')]"
                )
                print("✓ Found kessantanshin section")
            except:
                print("⚠ Kessantanshin section not found directly")

            # Find all PDF links on the page
            all_links = self.driver.find_elements(By.TAG_NAME, "a")

            for link in all_links:
                href = link.get_attribute("href")
                if href and ".pdf" in href.lower():
                    # Get the visible text near the link for context
                    parent_text = ""
                    try:
                        parent = link.find_element(By.XPATH, "..")
                        parent_text = parent.text
                    except:
                        pass

                    pdf_links.append({
                        'url': href,
                        'text': link.text,
                        'context': parent_text
                    })
                    print(f"  Found PDF: {link.text or 'Unnamed'}")

            print(f"✓ Found {len(pdf_links)} PDF links")

        except Exception as e:
            print(f"Error extracting PDF links: {e}")

        return pdf_links

    def determine_filename(self, pdf_info):
        """Determine the proper filename based on PDF context"""
        text = pdf_info.get('text', '')
        context = pdf_info.get('context', '')
        url = pdf_info.get('url', '')

        # Extract date patterns
        date_pattern = r'(\d{4})[/\-](\d{1,2})[/\-](\d{1,2})'
        date_match = re.search(date_pattern, text + ' ' + context)

        if date_match:
            year = date_match.group(1)
            month = int(date_match.group(2))
            day = int(date_match.group(3))
            date_str = f"{year}{month:02d}{day:02d}"
        else:
            date_str = datetime.now().strftime('%Y%m%d')

        # Determine fiscal year and quarter
        fy_year = None
        quarter = None

        # Check for FY patterns
        if '2025' in text + context:
            fy_year = '2025'
        elif '2024' in text + context:
            fy_year = '2024'
        elif '2023' in text + context:
            fy_year = '2023'

        # Check for quarter patterns
        if 'Q1' in text or '第1四半期' in context:
            quarter = 'Q1'
        elif 'Q2' in text or '第2四半期' in context:
            quarter = 'Q2'
        elif 'Q3' in text or '第3四半期' in context:
            quarter = 'Q3'
        elif 'Full' in text or '通期' in context or '本決算' in context:
            quarter = 'Full'

        # Generate filename
        if fy_year and quarter:
            filename = f"{self.company_code}_FY{fy_year}_{quarter}_{date_str}.pdf"
        else:
            # Fallback filename
            filename = f"{self.company_code}_kessan_{date_str}.pdf"

        return filename

    def download_pdf(self, pdf_url, filename):
        """Download a PDF file"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(pdf_url, headers=headers, timeout=30)
            response.raise_for_status()

            file_path = os.path.join(self.output_dir, filename)
            with open(file_path, 'wb') as f:
                f.write(response.content)

            print(f"✓ Downloaded: {filename}")
            return True

        except Exception as e:
            print(f"✗ Failed to download {filename}: {e}")
            return False

    def run(self):
        """Main execution method"""
        print("="*60)
        print(f"Kabutan PDF Downloader for Company {self.company_code}")
        print("="*60)

        if not self.setup_driver():
            return

        try:
            # Get PDF links
            pdf_links = self.get_pdf_links()

            if not pdf_links:
                print("No PDF links found")
                return

            # Download each PDF
            print(f"\nDownloading {len(pdf_links)} PDFs...")
            downloaded = 0

            for pdf_info in pdf_links:
                filename = self.determine_filename(pdf_info)
                file_path = os.path.join(self.output_dir, filename)

                # Skip if file already exists
                if os.path.exists(file_path):
                    print(f"⚠ Already exists: {filename}")
                    continue

                if self.download_pdf(pdf_info['url'], filename):
                    downloaded += 1
                    time.sleep(1)  # Be polite to the server

            print(f"\n✅ Downloaded {downloaded} new files")
            print(f"📁 Files saved to: {self.output_dir}")

        finally:
            if self.driver:
                self.driver.quit()
                print("✓ Browser closed")

def main():
    """Main function"""
    downloader = KabutanPDFDownloader(company_code='7042', headless=False)
    downloader.run()

if __name__ == "__main__":
    main()