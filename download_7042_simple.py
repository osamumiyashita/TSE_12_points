import os
import requests
from pathlib import Path

company_code = "7042"

# Create folder
output_dir = Path(f"G:/OneDrive - ジェイ・フェニックス・リサーチ株式会社/ドキュメント/4000_営業資料/LSS/ranking/web_search_listed_companies/{company_code}_アクセスグループ・ホールディングス/data/pdf/kabutan_kessantanshin")
output_dir.mkdir(parents=True, exist_ok=True)

# PDF URLs
pdfs = [
    ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100V1B6.pdf", "7042_FY2025_Q2_20241114.pdf"),
    ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100U1D8.pdf", "7042_FY2024_Full_20240515.pdf"),
    ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100T9G5.pdf", "7042_FY2024_Q3_20240214.pdf"),
    ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100SOD4.pdf", "7042_FY2024_Q2_20231114.pdf"),
    ("https://disclosure2dl.edinet-fsa.go.jp/searchdocument/pdf/S100S5GI.pdf", "7042_FY2024_Q1_20230814.pdf"),
]

headers = {'User-Agent': 'Mozilla/5.0'}

print(f"Downloading for {company_code}")

for url, filename in pdfs:
    filepath = output_dir / filename

    if filepath.exists():
        print(f"Skip: {filename}")
        continue

    print(f"Getting: {filename}")
    try:
        r = requests.get(url, headers=headers, timeout=30)
        if r.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(r.content)
            print(f"OK: {filename} ({len(r.content)/1024:.0f}KB)")
        else:
            print(f"Failed: {r.status_code}")
    except Exception as e:
        print(f"Error: {str(e)[:50]}")

print(f"\nDone! Files in: {output_dir}")