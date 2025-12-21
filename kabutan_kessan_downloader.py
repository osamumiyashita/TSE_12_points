"""
Kabutan Kessan-Tanshin (決算短信) Direct PDF Downloader
Downloads financial reports from Kabutan.jp with proper FY structure
Author: Claude
Date: 2025-12-05
"""

import os
import re
import time
import requests
from datetime import datetime
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

class KabutanKessanDownloader:
    """Download kessan-tanshin PDFs from Kabutan with FY-structured naming"""

    def __init__(self, company_code, company_name, base_dir, cookie_string):
        """
        Initialize the downloader

        Args:
            company_code: Stock code (e.g., '9252')
            company_name: Company name (e.g., 'ラストワンマイル')
            base_dir: Base directory for downloads
            cookie_string: Cookie string for authentication
        """
        self.company_code = company_code
        self.company_name = company_name
        self.base_dir = base_dir
        self.cookie_string = cookie_string

        # Create target directory
        self.target_dir = os.path.join(base_dir, f"{company_code}_{company_name}", "data", "kabutan_kessantanshin")
        os.makedirs(self.target_dir, exist_ok=True)

        # Setup headers with cookies
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
            'Cookie': cookie_string
        }

    def clean_filename(self, text):
        """Clean text for use in filename"""
        # Remove invalid characters
        text = re.sub(r'[<>:"/\\|?*\n\r\t]', '_', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        # Limit length
        if len(text) > 200:
            text = text[:200]
        return text.strip()

    def extract_fy_info(self, text):
        """
        Extract fiscal year information from the document title

        Returns:
            tuple: (fiscal_year, quarter, consolidated_flag)
        """
        # Extract fiscal year (e.g., 2025年3月期, 2024年12月期)
        fy_match = re.search(r'(\d{4})年(\d{1,2})月期', text)
        fiscal_year = None
        fiscal_month = None
        if fy_match:
            fiscal_year = fy_match.group(1)
            fiscal_month = fy_match.group(2).zfill(2)  # Ensure 2 digits

        # Extract quarter information
        quarter = None
        if '通期' in text or '期末' in text:
            quarter = 'FY'  # Full year
        elif '第1四半期' in text or '第１四半期' in text:
            quarter = 'Q1'
        elif '第2四半期' in text or '第２四半期' in text or '中間' in text:
            quarter = 'Q2'
        elif '第3四半期' in text or '第３四半期' in text:
            quarter = 'Q3'
        elif '第4四半期' in text or '第４四半期' in text:
            quarter = 'Q4'

        # Check if consolidated
        consolidated = '連結' in text

        # Extract accounting standard
        standard = 'JGAAP'  # Default
        if 'IFRS' in text or 'ＩＦＲＳ' in text:
            standard = 'IFRS'
        elif 'US GAAP' in text or '米国基準' in text:
            standard = 'USGAAP'

        return fiscal_year, fiscal_month, quarter, consolidated, standard

    def generate_structured_filename(self, text, download_date):
        """
        Generate structured filename with FY information

        Format: {company_code}_FY{fiscal_year}{month}_{quarter}_{standard}_{consolidated}_{date}.pdf
        Example: 9252_FY202503_Q1_JGAAP_consolidated_20251205.pdf
        """
        fy, fm, quarter, consolidated, standard = self.extract_fy_info(text)

        # Build filename components
        parts = [self.company_code]

        # Add FY info
        if fy and fm:
            parts.append(f"FY{fy}{fm}")
        else:
            parts.append("FY_unknown")

        # Add quarter
        if quarter:
            parts.append(quarter)
        else:
            parts.append("period_unknown")

        # Add standard
        parts.append(standard)

        # Add consolidated flag
        if consolidated:
            parts.append("consolidated")
        else:
            parts.append("standalone")

        # Add download date
        parts.append(download_date)

        # Join with underscores
        filename = "_".join(parts) + ".pdf"

        return filename

    def get_kessan_links(self):
        """Get all kessan-tanshin links from Kabutan disclosures page"""
        url = f'https://kabutan.jp/disclosures/?code={self.company_code}'

        print(f"Accessing Kabutan disclosures for company {self.company_code}...")
        print(f"URL: {url}")

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all links containing "決算短信"
            kessan_links = []
            for link in soup.find_all('a', href=True):
                text = link.get_text(strip=True)
                if '決算短信' in text:
                    full_url = urljoin('https://kabutan.jp', link['href'])
                    kessan_links.append({
                        'text': text,
                        'url': full_url
                    })

            print(f"Found {len(kessan_links)} kessan-tanshin documents")
            return kessan_links

        except requests.exceptions.RequestException as e:
            print(f"Error accessing Kabutan: {e}")
            return []

    def download_pdf(self, item, index, total):
        """Download a single PDF"""
        print(f"\n[{index}/{total}] Processing: {item['text'][:80]}...")
        print(f"  URL: {item['url']}")

        try:
            # Download PDF
            print("  Downloading PDF...")
            pdf_response = requests.get(item['url'], headers=self.headers, timeout=60)
            pdf_response.raise_for_status()

            # Verify it's a PDF
            content_type = pdf_response.headers.get('Content-Type', '')
            if 'pdf' not in content_type.lower() and pdf_response.content[:4] != b'%PDF':
                print(f"  WARNING: May not be a PDF (Content-Type: {content_type})")

            # Generate structured filename
            download_date = datetime.now().strftime('%Y%m%d')
            filename = self.generate_structured_filename(item['text'], download_date)
            filepath = os.path.join(self.target_dir, filename)

            # Save PDF
            with open(filepath, 'wb') as f:
                f.write(pdf_response.content)

            file_size = len(pdf_response.content) / 1024  # KB
            print(f"  ✓ Downloaded: {filename} ({file_size:.1f} KB)")

            # Also save with original title for reference
            original_filename = self.clean_filename(f"{self.company_code}_{download_date}_{item['text']}.pdf")
            original_filepath = os.path.join(self.target_dir, "original_names", original_filename)
            os.makedirs(os.path.dirname(original_filepath), exist_ok=True)
            with open(original_filepath, 'wb') as f:
                f.write(pdf_response.content)

            return True, filename

        except Exception as e:
            print(f"  ✗ Error: {str(e)}")
            return False, None

    def download_all(self, limit=None):
        """
        Download all kessan-tanshin PDFs

        Args:
            limit: Maximum number to download (None for all)
        """
        print("="*60)
        print(f"Kabutan Kessan-Tanshin Downloader")
        print(f"Company: {self.company_code} - {self.company_name}")
        print(f"Target Directory: {self.target_dir}")
        print("="*60)

        # Get list of kessan-tanshin documents
        kessan_links = self.get_kessan_links()

        if not kessan_links:
            print("No kessan-tanshin documents found")
            return

        # Apply limit if specified
        if limit:
            kessan_links = kessan_links[:limit]
            print(f"Limiting to first {limit} documents")

        # Download each PDF
        downloaded = []
        errors = []

        for i, item in enumerate(kessan_links, 1):
            success, filename = self.download_pdf(item, i, len(kessan_links))

            if success:
                downloaded.append(filename)
            else:
                errors.append(item['text'])

            # Rate limiting
            if i < len(kessan_links):
                time.sleep(1)

        # Summary
        print("\n" + "="*60)
        print("DOWNLOAD SUMMARY:")
        print(f"  ✓ Downloaded: {len(downloaded)} files")
        print(f"  ✗ Errors: {len(errors)}")
        print(f"  Total processed: {len(kessan_links)}")

        if downloaded:
            print(f"\n📁 Files saved to: {self.target_dir}")
            print("\nDownloaded files (structured naming):")
            for fname in downloaded:
                print(f"  - {fname}")

        if errors:
            print("\n⚠️ Failed downloads:")
            for err in errors:
                print(f"  - {err[:80]}")

        print("="*60)

        return {
            'downloaded': downloaded,
            'errors': errors,
            'total': len(kessan_links)
        }

def main():
    """Main function to download kessan-tanshin for company 9252"""

    # Configuration
    COMPANY_CODE = '9252'
    COMPANY_NAME = 'ラストワンマイル'
    BASE_DIR = r'G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies'

    # Cookie string from user
    COOKIE_STRING = """kensaku_stock_url=; _gcl_au=1.1.385585176.1764877041; SIT-e90c9ba9-b7f1-4c7f-a705-76d4af95a310=%7B%22data%22%3A%22H4sIAAAAAAAAA6tWyknMS1eyUspKjPcKUNJRKihNik8sUbIyNDczNDQ0NrU0szQ011EqSy0CKjLUMwAqSUxOhikxsTA3NzAxrAUANAnH6EcAAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; cookie_consent_data=%7B%22consent_id%22%3A%22CST-6a679f39-5291-4ba8-964c-6069a26a4723%22%2C%22data%22%3A%22H4sIAAAAAAAAA3WQS0%2FDMBCE%2F8ueE8kWTp3kFnqil6LCLaqsjR%2BVwUqieMNDiP%2BO01RQCTjuzOzo2%2F2A6Mkqb6CGh7vH3FZMVx1WeScdz4WWLkfJilxujEBXFXjDGWTwNE%2FKvpFCgprLjSilZIKv%2BrlrV2nOlqQflUFCqFs4FK4sZdJ295D1cwjHDPTQqw5jIujd8F8I1e9eNEoHjDFpTQjNycazmEYMQeE6ayQVCWlOsbaFLWdiWV5qs0TbhFd8j40m%2F2LhmKVAJfA6sB9pP9NqWcv%2Bsi43XPCvf%2FGNesX3g3bLS5fctO78FEkZH0f13PXpgO3QR9vTwZ58JDtZA59fcas3eqcBAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; _im_vid=01KBNDWZXNTWE8A6F2SQPXN9F2; _ga=GA1.1.419317917.1764877042; met_session=c938ae03602a21666caa9b7f218b9631ff2eac71; _unv_id=_unv_id; _clck=o8ypvt%5E2%5Eg1k%5E0%5E2164; FPLC=AANlm0UFojLas4S38R8tiKAgdjOAxJHzQs2kkA3DD9GHChxf2QXRxtSnUytfTiteHBadVMjFcDEGbBH%2BN%2BAsgR0JdnqlKGgHB078pfwX9uzF%2B8ziwVeetqQo3Gl91Q%3D%3D; _im_vid.1007135=01kbndx3v4ep9wv3; __gads=ID=13381f811cf771a5:T=1764877040:RT=1764877606:S=ALNI_MZbNt-ThMSIZjpGvYxA9Q8o11IbLA; __gpi=UID=0000104228a11450:T=1764877040:RT=1764877606:S=ALNI_MYWtm9tJh2yE0bQc4Pq5y1pjtVtnw; __eoi=ID=ae9b408336bb7e8c:T=1764877040:RT=1764877606:S=AA-AfjbXakwUiAqXTDdPN2wEcWyr; __qca=I0-1159946392-1764877610241; _unv_aid=1c99bba33ecc6e4e644f2d382d6ab60c; _ga_T4WG70S1DQ=GS2.1.s1764877041$o1$g1$t1764877838$j20$l0$h1683837789; _ga_QS6D4V0TQ9=GS2.1.s1764877043$o1$g1$t1764877839$j19$l0$h0; _ga_H7DJK5BYFD=GS2.1.s1764877045$o1$g1$t1764877841$j17$l0$h681878258; cto_bundle=Ely28l9oSjVQd0MwaW9tJTJGUHNYU3lYc1RlNWNTTSUyRm9NaXFlOXdVVzRCQlJCOXB0dXNDR25ZTk1UcUp3T0l2dXElMkZFdGJYVFM2WjRoc1BPemE3OXNWMkJ1Qlo3ak43bTI3QWk4ZWJoTmRPbENSOFU4cWE5YmZmTlh0SXlablh3NlMyMGZTWHcxbTl5Rko1S2Y1MSUyQkdGblRJZVNYdyUzRCUzRA; _clsk=f4cz4p%5E1764877843216%5E4%5E0%5Eh.clarity.ms%2Fcollect"""

    # Create downloader
    downloader = KabutanKessanDownloader(
        company_code=COMPANY_CODE,
        company_name=COMPANY_NAME,
        base_dir=BASE_DIR,
        cookie_string=COOKIE_STRING
    )

    # Download all kessan-tanshin
    result = downloader.download_all()

    return result

if __name__ == "__main__":
    main()