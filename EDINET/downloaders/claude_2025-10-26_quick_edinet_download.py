#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET 有価証券報告書 簡易ダウンローダー
Quick version for immediate execution
"""

import requests
import time
import os
from pathlib import Path
from datetime import datetime, timedelta

# 設定
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"

# ディレクトリ作成
Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)

def main():
    print("="*60)
    print("EDINET Securities Report Download Start")
    print("="*60)

    # Step 1: 証券コード読み込み
    print("\n[Step 1] Loading security code list...")
    with open(CODE_LIST_FILE, 'r') as f:
        codes = [line.strip().zfill(4) for line in f if line.strip().isdigit()]
    print(f"[OK] Loaded {len(codes)} security codes")

    # Step 2: EDINETコードマッピング取得
    print("\n[Step 2] Getting EDINET code mapping...")
    edinet_map = {}

    response = requests.get("https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelist")
    if response.status_code == 200:
        # CSVを一時保存して読み込み
        with open("temp_codelist.csv", 'wb') as f:
            f.write(response.content)

        # Pandas不要版 - 簡易パース (エンコーディングエラー対策)
        import csv

        # Try different encodings
        for encoding in ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig']:
            try:
                with open("temp_codelist.csv", 'r', encoding=encoding, errors='ignore') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('証券コード'):
                            try:
                                sec_code = str(int(float(row['証券コード']))).zfill(4)
                                edinet_map[sec_code] = {
                                    'edinet_code': row['EDINETコード'],
                                    'name': row['提出者名']
                                }
                            except:
                                pass
                break  # Success, exit the encoding loop
            except:
                continue  # Try next encoding

        os.remove("temp_codelist.csv")
        print(f"[OK] Mapped {len(edinet_map)} companies")

    # Step 3: 各企業の最新有報検索とダウンロード
    print(f"\n[Step 3] Starting download (Target: {len(codes)} companies)")

    success = 0
    failed = []
    processed = 0

    for code in codes:
        processed += 1

        if code not in edinet_map:
            print(f"[{processed}/{len(codes)}] [WARNING] {code}: EDINET code unknown")
            failed.append(code)
            continue

        edinet_info = edinet_map[code]
        company_name = edinet_info['name']
        edinet_code = edinet_info['edinet_code']

        print(f"[{processed}/{len(codes)}] Searching: {code} - {company_name}")

        # 最新有報検索（過去365日）
        found = False
        for days_ago in range(0, 365, 30):
            if found:
                break

            search_date = datetime.now() - timedelta(days=days_ago)
            url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents.json"
            params = {
                'date': search_date.strftime('%Y-%m-%d'),
                'type': 2  # 有価証券報告書
            }

            try:
                response = requests.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()

                    for doc in data.get('results', []):
                        if (doc.get('edinetCode') == edinet_code and
                            doc.get('docTypeCode') == '120'):  # 有価証券報告書

                            # ダウンロード実行
                            doc_id = doc['docID']
                            year = doc.get('periodEnd', '')[:4] if doc.get('periodEnd') else '2024'

                            # ファイル名生成
                            safe_name = "".join(c for c in company_name if c not in r'<>:"/\|?*')
                            filename = f"{code}_{safe_name}_{year}_有価証券報告書.zip"
                            filepath = Path(DOWNLOAD_DIR) / filename

                            # 既存チェック
                            if filepath.exists():
                                print(f"  ✓ 既存: {filename}")
                                success += 1
                                found = True
                                break

                            # ダウンロード（CSV優先）
                            for doc_type in [5, 1]:  # 5:CSV, 1:XBRL
                                download_url = f"https://disclosure2.edinet-fsa.go.jp/api/v2/documents/{doc_id}"
                                download_params = {'type': doc_type}

                                dl_response = requests.get(download_url, params=download_params, stream=True)
                                if dl_response.status_code == 200:
                                    # 保存
                                    with open(filepath, 'wb') as f:
                                        for chunk in dl_response.iter_content(chunk_size=8192):
                                            f.write(chunk)

                                    print(f"  [DOWNLOADED] {filename}")
                                    success += 1
                                    found = True
                                    break

                                time.sleep(0.5)

                            break

                time.sleep(0.5)

            except Exception as e:
                print(f"  [ERROR] {e}")

        if not found:
            print(f"  [NOT FOUND] {code} - {company_name}")
            failed.append(f"{code} - {company_name}")

    # 結果表示
    print("\n" + "="*60)
    print("[COMPLETED] Download Summary")
    print(f"  Success: {success} files")
    print(f"  Failed: {len(failed)} files")

    if failed:
        print("\nFailed companies:")
        for f in failed[:10]:
            print(f"  - {f}")
        if len(failed) > 10:
            print(f"  ... and {len(failed)-10} more")

    print(f"\n[SAVE PATH] {DOWNLOAD_DIR}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Process stopped by user")
    except Exception as e:
        print(f"\n[ERROR] {e}")