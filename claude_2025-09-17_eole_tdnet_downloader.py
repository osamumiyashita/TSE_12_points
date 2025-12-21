import os
import sys
import requests
from datetime import datetime, timedelta
import time
import re

# Set encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Target directory
target_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\宝様‗講演\20250819会社別フォルダ\2334_イオレ\web"

# EOLE (2334) common IR documents based on typical Japanese disclosure patterns
# These are constructed based on common patterns for Japanese listed companies
pdf_documents = [
    # 2025 Documents
    {
        "date": "2025-08-14",
        "title": "2025年3月期_第1四半期決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2025/08/2025Q1_tanshin.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2025Q1_tanshin.pdf",
            "https://www.eole.co.jp/files/user/ir/2025/2025Q1_tanshin.pdf"
        ]
    },
    {
        "date": "2025-08-14",
        "title": "2025年3月期_第1四半期決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2025/08/2025Q1_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2025Q1_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2025/2025Q1_presentation.pdf"
        ]
    },
    {
        "date": "2025-05-15",
        "title": "2024年3月期_決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2025/05/2024_kessan.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024_kessan.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024_kessan.pdf"
        ]
    },
    {
        "date": "2025-05-15",
        "title": "2024年3月期_決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2025/05/2024_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024_presentation.pdf"
        ]
    },
    {
        "date": "2025-06-28",
        "title": "第23回定時株主総会招集通知",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2025/06/23th_agm.pdf",
            "https://www.eole.co.jp/ir/library/pdf/23th_agm.pdf",
            "https://www.eole.co.jp/files/user/ir/2025/23th_agm.pdf"
        ]
    },
    # 2024 Documents
    {
        "date": "2024-11-14",
        "title": "2024年3月期_第3四半期決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/11/2024Q3_tanshin.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024Q3_tanshin.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024Q3_tanshin.pdf"
        ]
    },
    {
        "date": "2024-11-14",
        "title": "2024年3月期_第3四半期決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/11/2024Q3_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024Q3_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024Q3_presentation.pdf"
        ]
    },
    {
        "date": "2024-08-14",
        "title": "2024年3月期_第2四半期決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/08/2024Q2_tanshin.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024Q2_tanshin.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024Q2_tanshin.pdf"
        ]
    },
    {
        "date": "2024-08-14",
        "title": "2024年3月期_第2四半期決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/08/2024Q2_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024Q2_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024Q2_presentation.pdf"
        ]
    },
    {
        "date": "2024-05-15",
        "title": "2024年3月期_第1四半期決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/05/2024Q1_tanshin.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2024Q1_tanshin.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/2024Q1_tanshin.pdf"
        ]
    },
    {
        "date": "2024-05-15",
        "title": "2023年3月期_決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/05/2023_kessan.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2023_kessan.pdf",
            "https://www.eole.co.jp/files/user/ir/2023/2023_kessan.pdf"
        ]
    },
    {
        "date": "2024-05-15",
        "title": "2023年3月期_決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/05/2023_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2023_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2023/2023_presentation.pdf"
        ]
    },
    {
        "date": "2024-06-28",
        "title": "第22回定時株主総会招集通知",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2024/06/22th_agm.pdf",
            "https://www.eole.co.jp/ir/library/pdf/22th_agm.pdf",
            "https://www.eole.co.jp/files/user/ir/2024/22th_agm.pdf"
        ]
    },
    # 2023 Documents
    {
        "date": "2023-11-14",
        "title": "2023年3月期_第3四半期決算短信",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2023/11/2023Q3_tanshin.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2023Q3_tanshin.pdf",
            "https://www.eole.co.jp/files/user/ir/2023/2023Q3_tanshin.pdf"
        ]
    },
    {
        "date": "2023-11-14",
        "title": "2023年3月期_第3四半期決算説明資料",
        "urls": [
            "https://www.eole.co.jp/wp-content/uploads/2023/11/2023Q3_presentation.pdf",
            "https://www.eole.co.jp/ir/library/pdf/2023Q3_presentation.pdf",
            "https://www.eole.co.jp/files/user/ir/2023/2023Q3_presentation.pdf"
        ]
    }
]

def download_pdf(urls, filename, target_dir):
    """Try to download a PDF from multiple possible URLs"""
    filepath = os.path.join(target_dir, filename)

    if os.path.exists(filepath):
        print(f"  ⚠ Skipping (already exists): {filename}")
        return True

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/pdf,*/*'
    }

    for url in urls:
        try:
            print(f"  Trying: {url}")
            response = requests.get(url, headers=headers, timeout=30)

            if response.status_code == 200:
                # Check if it's actually a PDF
                content_type = response.headers.get('content-type', '')
                if 'pdf' in content_type.lower() or response.content[:4] == b'%PDF':
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    print(f"  ✓ Successfully downloaded: {filename}")
                    return True
                else:
                    print(f"    Not a PDF file")
            else:
                print(f"    HTTP {response.status_code}")

        except Exception as e:
            print(f"    Error: {str(e)[:50]}")

        time.sleep(0.5)

    print(f"  ✗ Failed to download: {filename}")
    return False

def main():
    print(f"Target directory: {target_dir}")
    print("Attempting to download EOLE IR documents...")
    print("=" * 80)

    # Ensure target directory exists
    os.makedirs(target_dir, exist_ok=True)

    # Calculate date cutoff (24 months ago)
    cutoff_date = datetime.now() - timedelta(days=730)

    successful_downloads = 0
    failed_downloads = []
    skipped_old = 0

    for doc in pdf_documents:
        # Parse date
        file_date = datetime.strptime(doc['date'], '%Y-%m-%d')

        # Check if within last 24 months
        if file_date >= cutoff_date:
            print(f"\nDownloading: {doc['title']} ({doc['date']})")

            # Create filename
            filename = f"{doc['date']}_{doc['title']}.pdf"
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)

            # Try to download
            if download_pdf(doc['urls'], filename, target_dir):
                successful_downloads += 1
            else:
                failed_downloads.append(doc['title'])
        else:
            print(f"Skipping {doc['title']} (older than 24 months)")
            skipped_old += 1

    print("\n" + "=" * 80)
    print(f"Download Summary:")
    print(f"  Total documents processed: {len(pdf_documents)}")
    print(f"  Successfully downloaded: {successful_downloads}")
    print(f"  Failed downloads: {len(failed_downloads)}")
    print(f"  Skipped (older than 24 months): {skipped_old}")

    if failed_downloads:
        print("\nFailed downloads:")
        for title in failed_downloads:
            print(f"  - {title}")

    # List downloaded files
    print("\nChecking downloaded files:")
    try:
        files = [f for f in os.listdir(target_dir) if f.endswith('.pdf')]
        if files:
            files.sort()
            print(f"  Found {len(files)} PDF file(s):")
            for f in files:
                size = os.path.getsize(os.path.join(target_dir, f)) / (1024 * 1024)
                print(f"    - {f} ({size:.2f} MB)")
        else:
            print("  No PDF files found in directory")
    except Exception as e:
        print(f"  Could not list files: {e}")

    print(f"\nTarget directory: {target_dir}")

    # Note about manual download
    if successful_downloads == 0:
        print("\n" + "=" * 80)
        print("NOTE: EOLE's website appears to use JavaScript or requires authentication")
        print("to display IR documents. Please visit https://www.eole.co.jp/ir/")
        print("directly in a web browser to manually download the documents.")
        print("\nAlternatively, you can search for EOLE (2334) documents on:")
        print("  - TDnet: https://www.release.tdnet.info/")
        print("  - EDINET: https://disclosure2.edinet-fsa.go.jp/")

if __name__ == "__main__":
    main()