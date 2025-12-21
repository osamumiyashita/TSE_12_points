import os
import sys
import requests
from datetime import datetime, timedelta
import time
from urllib.parse import urljoin, urlparse
import re

# Set encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Target directory
target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\宝様‗講演\20250819会社別フォルダ\3350_メタプラネット\WEB"

# List of PDFs to download with correct URLs
pdf_files = [
    # 2025 Q2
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
    # 2025-2027 Bitcoin Plan
    {
        "date": "2025-06-06",
        "title": "2025-2027ビットコイン計画_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/34f1c60d-801a-4005-8ef9-6bc20955f295/2025-2027-bitcoin-plan-20250610T144043295Z.pdf"
    },
    {
        "date": "2025-06-06",
        "title": "2025-2027_Bitcoin_Plan_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/34f1c60d-801a-4005-8ef9-6bc20955f295/2025-2027-bitcoin-plan-20250610T144043295Z.pdf"
    },
    # Q1 2025
    {
        "date": "2025-05-14",
        "title": "2025年第1四半期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/67fa9191-0efa-467e-8996-71a68ab3a62f/q1-2025-earnings-presentation-20250514T192554478Z.pdf"
    },
    {
        "date": "2025-05-14",
        "title": "2025年第1四半期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/67fa9191-0efa-467e-8996-71a68ab3a62f/q1-2025-earnings-presentation-20250514T192554478Z.pdf"
    },
    # 26th Annual General Meeting
    {
        "date": "2025-03-24",
        "title": "第26期定時株主総会プレゼンテーション資料",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/d8a68c90-e707-44c7-9495-060fc18e841a/26th-annual-general-meeting-presentation-20250515T175735949Z.pdf"
    },
    # Q4 2024
    {
        "date": "2025-02-10",
        "title": "2024年第4四半期および通期決算_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/2169c8f6-77a4-432c-9355-5fece2f9563e/q4-full-year-2024-financial-results-20250515T175058752Z.pdf"
    },
    {
        "date": "2025-02-10",
        "title": "2024年第4四半期および通期決算_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/2169c8f6-77a4-432c-9355-5fece2f9563e/q4-and-full-year-2024-financial-results-20250515T175759853Z.pdf"
    },
    # 21 Million Plan
    {
        "date": "2025-01-06",
        "title": "21ミリオン・プラン補足資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/f314907c-1216-47a7-a576-86996a1bc643/21-million-plan-supplementary-material-20250515T175637824Z.pdf"
    },
    {
        "date": "2025-01-06",
        "title": "21_Million_Plan_Supplementary_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/f314907c-1216-47a7-a576-86996a1bc643/21-million-plan-supplementary-material-20250515T175637824Z.pdf"
    },
    {
        "date": "2025-01-06",
        "title": "21ミリオン・プラン_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/80c87e2f-bfa7-4dac-9e38-5a039f2befd0/21-million-plan-20250515T175617424Z.pdf"
    },
    {
        "date": "2025-01-06",
        "title": "21_Million_Plan_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/80c87e2f-bfa7-4dac-9e38-5a039f2befd0/21-million-plan-20250515T175617424Z.pdf"
    },
    # Q3 2024
    {
        "date": "2024-11-13",
        "title": "2024年12月期第3四半期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/09e0cc95-bb01-4c36-a0dd-1e1b27b82bc5/q3-2024-results-20250515T175530052Z.pdf"
    },
    {
        "date": "2024-11-13",
        "title": "2024年12月期第3四半期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/09e0cc95-bb01-4c36-a0dd-1e1b27b82bc5/q3-2024-results-20250515T175530052Z.pdf"
    },
    # Strategic Capital Alliance
    {
        "date": "2024-10-23",
        "title": "Strategic_Capital_Alliance_Presentation",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/a10e1e96-96ec-49e3-ad02-42e5b90b3fb3/strategic-capital-alliance-presentation-20250515T175456951Z.pdf"
    },
    # Q2 2024
    {
        "date": "2024-08-14",
        "title": "2024年12月期第2四半期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/e1c19e15-bc24-4fbe-ba20-f8c86dd7e93c/q2-2024-earnings-presentation-20250515T175423250Z.pdf"
    },
    {
        "date": "2024-08-14",
        "title": "2024年12月期第2四半期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/e1c19e15-bc24-4fbe-ba20-f8c86dd7e93c/q2-2024-earnings-presentation-20250515T175423250Z.pdf"
    },
    # Q1 2024
    {
        "date": "2024-05-17",
        "title": "2024年12月期第1四半期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/d826c9c2-3b5f-4faf-9f55-c72f802b7b77/q1-2024-earnings-presentation-20250515T175333449Z.pdf"
    },
    {
        "date": "2024-05-17",
        "title": "2024年12月期第1四半期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/d826c9c2-3b5f-4faf-9f55-c72f802b7b77/q1-2024-earnings-presentation-20250515T175333449Z.pdf"
    },
    # 25th Annual General Meeting
    {
        "date": "2024-03-26",
        "title": "第25期定時株主総会招集通知",
        "url": "https://contents.xj-storage.jp/xcontents/33500/f37c7a0f/d3d3/432f/8e91/1e08bb0e0f89/140120240305459879.pdf"
    },
    # FY 2023 Annual
    {
        "date": "2024-02-14",
        "title": "2023年12月期通期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/8a6c2b0e-fbb1-4848-b96a-e1b18e087a47/annual-2023-financial-results-20250515T175230347Z.pdf"
    },
    {
        "date": "2024-02-14",
        "title": "2023年12月期通期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/8a6c2b0e-fbb1-4848-b96a-e1b18e087a47/annual-2023-financial-results-20250515T175230347Z.pdf"
    },
    # Q3 2023
    {
        "date": "2023-11-15",
        "title": "2023年12月期第3四半期決算説明資料_JP",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/jp/7ad946a8-18f3-4ee1-ab65-0dd59802e06c/q3-2023-earnings-presentation-20250515T175156545Z.pdf"
    },
    {
        "date": "2023-11-15",
        "title": "2023年12月期第3四半期決算説明資料_EN",
        "url": "https://aqsmixvnbavrufgttwsn.supabase.co/storage/v1/object/public/media-resources/en/7ad946a8-18f3-4ee1-ab65-0dd59802e06c/q3-2023-earnings-presentation-20250515T175156545Z.pdf"
    }
]

def download_pdf(url, filename, target_dir):
    """Download a PDF file from URL to target directory"""
    try:
        # Create full file path
        filepath = os.path.join(target_dir, filename)

        # Check if file already exists
        if os.path.exists(filepath):
            print(f"  ⚠ Skipping (already exists): {filename}")
            return True

        # Download the file
        print(f"Downloading: {filename}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"  ✓ Successfully downloaded: {filename}")
            return True
        else:
            print(f"  ✗ Failed to download {filename}: HTTP {response.status_code}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"  ✗ Network error downloading {filename}: {str(e)}")
        return False
    except Exception as e:
        print(f"  ✗ Error downloading {filename}: {str(e)}")
        return False

def main():
    print(f"Target directory: {target_dir}")
    print(f"Starting download of {len(pdf_files)} PDF files from the last 24 months...")
    print("=" * 80)

    # Ensure target directory exists
    os.makedirs(target_dir, exist_ok=True)

    # Calculate date cutoff (24 months ago)
    cutoff_date = datetime.now() - timedelta(days=730)

    successful_downloads = 0
    failed_downloads = []
    skipped_old = 0

    for pdf in pdf_files:
        # Parse date
        file_date = datetime.strptime(pdf['date'], '%Y-%m-%d')

        # Check if within last 24 months
        if file_date >= cutoff_date:
            # Create filename with date prefix for better organization
            filename = f"{pdf['date']}_{pdf['title']}.pdf"

            # Clean filename (remove invalid characters)
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)

            # Download the file
            if download_pdf(pdf['url'], filename, target_dir):
                successful_downloads += 1
            else:
                failed_downloads.append(pdf['title'])

            # Small delay between downloads to be respectful
            time.sleep(0.5)
        else:
            print(f"Skipping {pdf['title']} (older than 24 months)")
            skipped_old += 1

    print("=" * 80)
    print(f"\nDownload Summary:")
    print(f"  Total files processed: {len(pdf_files)}")
    print(f"  Successfully downloaded: {successful_downloads}")
    print(f"  Failed downloads: {len(failed_downloads)}")
    print(f"  Skipped (older than 24 months): {skipped_old}")

    if failed_downloads:
        print("\nFailed downloads:")
        for title in failed_downloads:
            print(f"  - {title}")

    print(f"\nAll downloaded files are saved in:")
    print(f"  {target_dir}")

    # List downloaded files
    print("\nDownloaded files:")
    try:
        files = [f for f in os.listdir(target_dir) if f.endswith('.pdf')]
        files.sort()
        for f in files:
            size = os.path.getsize(os.path.join(target_dir, f)) / (1024 * 1024)  # Size in MB
            print(f"  - {f} ({size:.2f} MB)")
    except Exception as e:
        print(f"  Could not list files: {e}")

if __name__ == "__main__":
    main()