import os
import sys
import requests
from datetime import datetime, timedelta
import time
from urllib.parse import urljoin, urlparse

# Set encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Target directory
target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\宝様‗講演\20250819会社別フォルダ\3350_メタプラネット\WEB"

# Base URL for relative paths
base_url = "https://metaplanet.jp/"

# List of PDFs to download (from the last 24 months)
pdf_files = [
    {
        "date": "2025-08-13",
        "title": "2025年12月期第2四半期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/ce565d8a/90e9/4828/be47/bf3f384b62f5/140120250812539347.pdf"
    },
    {
        "date": "2025-08-13",
        "title": "2025年12月期第2四半期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/ad627641/f617/4360/ba02/0f0d82493839/140120250812539350.pdf"
    },
    {
        "date": "2025-06-06",
        "title": "2025-2027ビットコイン計画_JP",
        "url": "jp/34f1c60d-801a-4005-8ef9-6bc20955f295/2025-2027-bitcoin-plan-20250610T144043295Z.pdf"
    },
    {
        "date": "2025-06-06",
        "title": "2025-2027_Bitcoin_Plan_EN",
        "url": "en/34f1c60d-801a-4005-8ef9-6bc20955f295/2025-2027-bitcoin-plan-20250610T144043295Z.pdf"
    },
    {
        "date": "2025-03-24",
        "title": "第26期定時株主総会プレゼンテーション資料",
        "url": "en/d8a68c90-e707-44c7-9495-060fc18e841a/26th-annual-general-meeting-presentation-20250515T175735949Z.pdf"
    },
    {
        "date": "2025-02-10",
        "title": "2024年第4四半期および通期決算_JP",
        "url": "jp/2169c8f6-77a4-432c-9355-5fece2f9563e/q4-and-full-year-2024-financial-results-20250515T175759853Z.pdf"
    },
    {
        "date": "2025-02-10",
        "title": "2024年第4四半期および通期決算_EN",
        "url": "en/2169c8f6-77a4-432c-9355-5fece2f9563e/q4-and-full-year-2024-financial-results-20250515T175759853Z.pdf"
    },
    {
        "date": "2024-11-13",
        "title": "2024年12月期第3四半期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/ea59be24/37d1/4e9e/a477/15bc9413a2f0/140120241113493329.pdf"
    },
    {
        "date": "2024-11-13",
        "title": "2024年12月期第3四半期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/f2bc3331/5b24/421a/afca/e05e3e72dd86/140120241113493332.pdf"
    },
    {
        "date": "2024-08-14",
        "title": "2024年12月期第2四半期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/d37e5302/c69a/4fb1/a46f/9797e6f0f63f/140120240814486209.pdf"
    },
    {
        "date": "2024-08-14",
        "title": "2024年12月期第2四半期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/a6e6e3e7/5d09/405e/a8c5/1e582cff97d2/140120240814486210.pdf"
    },
    {
        "date": "2024-05-17",
        "title": "2024年12月期第1四半期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/50f032ff/a227/4d40/a04f/f23797fb8901/140120240517469609.pdf"
    },
    {
        "date": "2024-05-17",
        "title": "2024年12月期第1四半期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/5e59c2da/e32f/4ae0/a659/c963e87bc72f/140120240517469610.pdf"
    },
    {
        "date": "2024-02-14",
        "title": "2023年12月期通期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/7e4b0b4f/1c82/4e30/89f5/b05e87b2f316/140120240214458651.pdf"
    },
    {
        "date": "2024-02-14",
        "title": "2023年12月期通期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/e66bf6c5/e48f/47f8/b477/53f3c7bc5dc9/140120240214458653.pdf"
    },
    {
        "date": "2024-03-26",
        "title": "第25期定時株主総会招集通知",
        "url": "https://contents.xj-storage.jp/xcontents/33500/f37c7a0f/d3d3/432f/8e91/1e08bb0e0f89/140120240305459879.pdf"
    },
    {
        "date": "2023-11-15",
        "title": "2023年12月期第3四半期決算説明資料_JP",
        "url": "https://contents.xj-storage.jp/xcontents/33500/3b65bb9f/8c4e/404c/9737/a89f88cebdae/140120231115451877.pdf"
    },
    {
        "date": "2023-11-15",
        "title": "2023年12月期第3四半期決算説明資料_EN",
        "url": "https://contents.xj-storage.jp/xcontents/33500/3c960ae4/c089/441a/b0a0/872f3f067b48/140120231115451879.pdf"
    }
]

def download_pdf(url, filename, target_dir):
    """Download a PDF file from URL to target directory"""
    try:
        # Handle relative URLs
        if not url.startswith('http'):
            url = urljoin(base_url, url)

        # Create full file path
        filepath = os.path.join(target_dir, filename)

        # Download the file
        print(f"Downloading: {filename}")
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)

        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"  ✓ Successfully downloaded: {filename}")
            return True
        else:
            print(f"  ✗ Failed to download {filename}: HTTP {response.status_code}")
            return False

    except Exception as e:
        print(f"  ✗ Error downloading {filename}: {str(e)}")
        return False

def main():
    print(f"Target directory: {target_dir}")
    print(f"Starting download of {len(pdf_files)} PDF files from the last 24 months...")
    print("=" * 80)

    # Calculate date cutoff (24 months ago)
    cutoff_date = datetime.now() - timedelta(days=730)

    successful_downloads = 0
    failed_downloads = []

    for pdf in pdf_files:
        # Parse date
        file_date = datetime.strptime(pdf['date'], '%Y-%m-%d')

        # Check if within last 24 months
        if file_date >= cutoff_date:
            # Create filename with date prefix for better organization
            filename = f"{pdf['date']}_{pdf['title']}.pdf"

            # Clean filename (remove invalid characters)
            filename = filename.replace('/', '_').replace('\\', '_').replace(':', '_')

            # Download the file
            if download_pdf(pdf['url'], filename, target_dir):
                successful_downloads += 1
            else:
                failed_downloads.append(pdf['title'])

            # Small delay between downloads to be respectful
            time.sleep(1)
        else:
            print(f"Skipping {pdf['title']} (older than 24 months)")

    print("=" * 80)
    print(f"\nDownload Summary:")
    print(f"  Total files processed: {len(pdf_files)}")
    print(f"  Successfully downloaded: {successful_downloads}")
    print(f"  Failed downloads: {len(failed_downloads)}")

    if failed_downloads:
        print("\nFailed downloads:")
        for title in failed_downloads:
            print(f"  - {title}")

    print(f"\nAll downloaded files are saved in:")
    print(f"  {target_dir}")

if __name__ == "__main__":
    main()