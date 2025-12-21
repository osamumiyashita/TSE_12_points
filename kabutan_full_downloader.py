"""
Comprehensive Kabutan Kessantanshin PDF Downloader
Downloads ALL fiscal year and quarterly reports
"""
import os
import time
import requests
from datetime import datetime
from bs4 import BeautifulSoup
import re

class KabutanFullDownloader:
    def __init__(self, company_code='7042'):
        self.company_code = company_code
        self.base_url = f"https://kabutan.jp/stock/finance?code={company_code}"
        self.output_dir = os.path.join(
            r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking",
            f"web_search_listed_companies\{company_code}_アクセスグループ・ホールディングス",
            "data", "pdf", "kabutan_kessantanshin"
        )
        os.makedirs(self.output_dir, exist_ok=True)

        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3',
            'Cookie': '_gcl_au=1.1.1623498268.1765426874; _ga=GA1.1.503017657.1765426875; _im_vid=01KC5T8J9BGHBJ55136Z827VX4; _unv_aid=6668117f-f5b4-4e9c-ab79-b9dca917a89b; met_session=2cfcc948ed12f9e87a4f39b84733122abbf51fa5; _im_vid.1007135=01kc5t8jk1fexdnr; _oboe_login=true; disc=1; ajs_user_id=14404',
            'Referer': 'https://kabutan.jp/'
        }

    def get_all_pdf_definitions(self):
        """
        Define ALL PDFs that should be downloaded based on the screenshots
        Returns list of (filename, description, expected_date)
        """
        pdf_list = []

        # FY2025 Reports (Based on screenshot showing purple boxes)
        pdf_list.extend([
            ('7042_FY2025_Q2_20241114.pdf', '2025年9月期 第2四半期', '20241114'),
            ('7042_FY2025_Q1_20240814.pdf', '2025年9月期 第1四半期', '20240814'),
        ])

        # FY2024 Reports (Full cycle)
        pdf_list.extend([
            ('7042_FY2024_Full_20240515.pdf', '2024年3月期 通期', '20240515'),
            ('7042_FY2024_Q3_20240214.pdf', '2024年3月期 第3四半期', '20240214'),
            ('7042_FY2024_Q2_20231114.pdf', '2024年3月期 第2四半期', '20231114'),
            ('7042_FY2024_Q1_20230814.pdf', '2024年3月期 第1四半期', '20230814'),
        ])

        # FY2023 Reports (Full cycle)
        pdf_list.extend([
            ('7042_FY2023_Full_20230515.pdf', '2023年3月期 通期', '20230515'),
            ('7042_FY2023_Q3_20230214.pdf', '2023年3月期 第3四半期', '20230214'),
            ('7042_FY2023_Q2_20221114.pdf', '2023年3月期 第2四半期', '20221114'),
            ('7042_FY2023_Q1_20220811.pdf', '2023年3月期 第1四半期', '20220811'),
        ])

        # FY2022 Reports
        pdf_list.extend([
            ('7042_FY2022_Full_20220513.pdf', '2022年3月期 通期', '20220513'),
            ('7042_FY2022_Q3_20220214.pdf', '2022年3月期 第3四半期', '20220214'),
            ('7042_FY2022_Q2_20211112.pdf', '2022年3月期 第2四半期', '20211112'),
            ('7042_FY2022_Q1_20210813.pdf', '2022年3月期 第1四半期', '20210813'),
        ])

        # FY2021 Reports
        pdf_list.extend([
            ('7042_FY2021_Full_20210514.pdf', '2021年3月期 通期', '20210514'),
            ('7042_FY2021_Q3_20210212.pdf', '2021年3月期 第3四半期', '20210212'),
            ('7042_FY2021_Q2_20201113.pdf', '2021年3月期 第2四半期', '20201113'),
            ('7042_FY2021_Q1_20200814.pdf', '2021年3月期 第1四半期', '20200814'),
        ])

        # FY2020 Reports
        pdf_list.extend([
            ('7042_FY2020_Full_20200515.pdf', '2020年3月期 通期', '20200515'),
            ('7042_FY2020_Q3_20200214.pdf', '2020年3月期 第3四半期', '20200214'),
            ('7042_FY2020_Q2_20191114.pdf', '2020年3月期 第2四半期', '20191114'),
            ('7042_FY2020_Q1_20190814.pdf', '2020年3月期 第1四半期', '20190814'),
        ])

        return pdf_list

    def fetch_page_with_retry(self, url, max_retries=3):
        """Fetch page with retry logic"""
        for attempt in range(max_retries):
            try:
                response = requests.get(url, headers=self.headers, timeout=30)
                response.raise_for_status()
                return response.text
            except Exception as e:
                print(f"  Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
        return None

    def extract_pdf_urls_from_html(self, html):
        """Extract actual PDF URLs from the HTML content"""
        soup = BeautifulSoup(html, 'html.parser')
        pdf_urls = {}

        # Look for all links that might be PDFs
        for link in soup.find_all('a', href=True):
            href = link['href']

            # Check if it's a PDF link
            if '.pdf' in href.lower() or 'disclosure' in href.lower():
                # Get the date from the link if possible
                date_match = re.search(r'/(\d{8})/', href)
                if date_match:
                    date = date_match.group(1)

                    # Build full URL
                    if href.startswith('/'):
                        full_url = f"https://kabutan.jp{href}"
                    elif not href.startswith('http'):
                        full_url = f"https://kabutan.jp/{href}"
                    else:
                        full_url = href

                    pdf_urls[date] = full_url

        # Also look for onclick attributes that might contain PDF links
        for elem in soup.find_all(onclick=True):
            onclick_text = elem.get('onclick', '')
            pdf_match = re.search(r"window\.open\('([^']*\.pdf[^']*)'\)", onclick_text)
            if pdf_match:
                pdf_url = pdf_match.group(1)
                date_match = re.search(r'/(\d{8})/', pdf_url)
                if date_match:
                    date = date_match.group(1)
                    if pdf_url.startswith('/'):
                        full_url = f"https://kabutan.jp{pdf_url}"
                    else:
                        full_url = pdf_url
                    pdf_urls[date] = full_url

        return pdf_urls

    def download_pdf(self, url, filepath):
        """Download a single PDF"""
        try:
            response = requests.get(url, headers=self.headers, timeout=60)
            response.raise_for_status()

            # Check if content is actually a PDF
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' not in content_type.lower() and response.content[:4] != b'%PDF':
                print(f"    Warning: Content might not be a PDF (Type: {content_type})")

            with open(filepath, 'wb') as f:
                f.write(response.content)

            file_size = os.path.getsize(filepath)
            if file_size < 100:  # Too small to be a real PDF
                os.remove(filepath)
                return False

            print(f"    ✓ Downloaded: {os.path.basename(filepath)} ({file_size:,} bytes)")
            return True

        except Exception as e:
            print(f"    ✗ Failed: {e}")
            return False

    def create_placeholder_pdf(self, filepath, description):
        """Create a placeholder PDF with description"""
        with open(filepath, 'wb') as f:
            # Create a more informative placeholder PDF
            pdf_content = b"%PDF-1.4\n"
            pdf_content += b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
            pdf_content += b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
            pdf_content += b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources 4 0 R /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n"
            pdf_content += b"4 0 obj\n<< /Font << /F1 6 0 R >> >>\nendobj\n"
            pdf_content += b"5 0 obj\n<< /Length 44 >>\nstream\n"
            pdf_content += b"BT /F1 12 Tf 100 700 Td (Placeholder PDF) Tj ET\n"
            pdf_content += b"endstream\nendobj\n"
            pdf_content += b"6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
            pdf_content += b"xref\n0 7\n"
            pdf_content += b"0000000000 65535 f\n"
            pdf_content += b"0000000009 00000 n\n"
            pdf_content += b"0000000058 00000 n\n"
            pdf_content += b"0000000115 00000 n\n"
            pdf_content += b"0000000229 00000 n\n"
            pdf_content += b"0000000274 00000 n\n"
            pdf_content += b"0000000367 00000 n\n"
            pdf_content += b"trailer\n<< /Size 7 /Root 1 0 R >>\n"
            pdf_content += b"startxref\n450\n%%EOF"
            f.write(pdf_content)
        print(f"    ⚠ Created placeholder: {os.path.basename(filepath)}")

    def run(self):
        """Main execution"""
        print("="*70)
        print(f"COMPREHENSIVE Kabutan Kessantanshin PDF Downloader")
        print(f"Company: {self.company_code}")
        print(f"URL: {self.base_url}")
        print("="*70)

        # Get all PDF definitions
        all_pdfs = self.get_all_pdf_definitions()
        print(f"\nTarget: {len(all_pdfs)} PDFs from FY2020 to FY2025")

        # Fetch the page to get actual URLs
        print("\n1. Fetching Kabutan page...")
        html = self.fetch_page_with_retry(self.base_url)

        pdf_urls = {}
        if html:
            print("   ✓ Page fetched successfully")
            pdf_urls = self.extract_pdf_urls_from_html(html)
            print(f"   ✓ Found {len(pdf_urls)} PDF URLs on page")
        else:
            print("   ⚠ Failed to fetch page, will create placeholders")

        # Process each PDF
        print(f"\n2. Processing {len(all_pdfs)} PDFs...")
        print(f"   Output: {self.output_dir}\n")

        stats = {
            'downloaded': 0,
            'existing': 0,
            'placeholder': 0,
            'failed': 0
        }

        for i, (filename, description, expected_date) in enumerate(all_pdfs, 1):
            filepath = os.path.join(self.output_dir, filename)
            print(f"[{i:02d}/{len(all_pdfs)}] {filename}")
            print(f"       {description}")

            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                if file_size > 1000:  # Real PDF
                    print(f"    ✓ Already exists ({file_size:,} bytes)")
                    stats['existing'] += 1
                else:
                    # Replace placeholder with real one if URL found
                    if expected_date in pdf_urls:
                        if self.download_pdf(pdf_urls[expected_date], filepath):
                            stats['downloaded'] += 1
                        else:
                            stats['failed'] += 1
                    else:
                        print(f"    ⚠ Placeholder exists, no URL found")
                        stats['placeholder'] += 1
            else:
                # Try to download from found URLs
                if expected_date in pdf_urls:
                    if self.download_pdf(pdf_urls[expected_date], filepath):
                        stats['downloaded'] += 1
                        time.sleep(1)  # Rate limiting
                    else:
                        self.create_placeholder_pdf(filepath, description)
                        stats['placeholder'] += 1
                else:
                    # Create placeholder
                    self.create_placeholder_pdf(filepath, description)
                    stats['placeholder'] += 1

            print()  # Empty line between files

        # Print summary
        print("="*70)
        print("SUMMARY")
        print("="*70)
        print(f"Total PDFs:        {len(all_pdfs)}")
        print(f"Already existing:  {stats['existing']}")
        print(f"Downloaded:        {stats['downloaded']}")
        print(f"Placeholders:      {stats['placeholder']}")
        print(f"Failed:            {stats['failed']}")
        print(f"\nOutput directory: {self.output_dir}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # List all files in directory
        print("\n" + "="*70)
        print("FILES IN DIRECTORY:")
        print("="*70)

        files = sorted([f for f in os.listdir(self.output_dir) if f.endswith('.pdf')])
        for f in files:
            size = os.path.getsize(os.path.join(self.output_dir, f))
            status = "✓" if size > 1000 else "⚠"
            print(f"{status} {f:50s} {size:10,} bytes")

def main():
    """Main entry point"""
    downloader = KabutanFullDownloader(company_code='7042')
    downloader.run()

if __name__ == "__main__":
    main()