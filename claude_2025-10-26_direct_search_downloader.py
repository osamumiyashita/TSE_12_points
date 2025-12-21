#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET 有価証券報告書 Direct Search Downloader
証券コードから直接検索してダウンロード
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

def load_codes():
    """証券コード読み込み"""
    codes = []
    with open(CODE_LIST_FILE, 'r') as f:
        for line in f:
            code = line.strip()
            if code and code.isdigit():
                codes.append(code.zfill(4))
    return codes

def search_documents_by_date(date_str):
    """特定日付の有価証券報告書を検索"""
    url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents.json"
    params = {
        'date': date_str,
        'type': 2  # 有価証券報告書
    }

    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def download_document(doc_id, security_code, company_name, year):
    """ドキュメントをダウンロード"""
    # ファイル名生成
    safe_name = "".join(c for c in company_name if c not in r'<>:"/\|?*')[:50]
    filename = f"{security_code}_{safe_name}_{year}_有価証券報告書.zip"
    filepath = Path(DOWNLOAD_DIR) / filename

    # 既存チェック
    if filepath.exists():
        return True

    # ダウンロード試行（CSV優先）
    for doc_type in [5, 1]:  # 5:CSV, 1:XBRL
        url = f"https://disclosure2.edinet-fsa.go.jp/api/v2/documents/{doc_id}"
        params = {'type': doc_type}

        try:
            response = requests.get(url, params=params, stream=True)
            if response.status_code == 200:
                # ダウンロード
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                return True
        except:
            pass

        time.sleep(0.5)

    return False

def main():
    print("="*60)
    print("EDINET Direct Search Downloader")
    print("="*60)

    # 証券コード読み込み
    codes = load_codes()
    print(f"Loaded {len(codes)} security codes")

    # 証券コードのセットを作成
    code_set = set(codes)

    # 結果を格納
    found_docs = {}
    success = 0
    processed = 0

    # 過去365日を検索
    print("\nSearching for documents...")
    for days_ago in range(0, 365, 1):
        search_date = datetime.now() - timedelta(days=days_ago)
        date_str = search_date.strftime('%Y-%m-%d')

        print(f"Searching {date_str}...", end='\r')

        data = search_documents_by_date(date_str)
        if data and data.get('results'):
            for doc in data['results']:
                # 有価証券報告書のみ
                if doc.get('docTypeCode') != '120':
                    continue

                # 証券コードチェック
                sec_code = doc.get('secCode', '')
                if sec_code:
                    # 証券コードを4桁に整形
                    sec_code_4 = sec_code[:4] if len(sec_code) >= 4 else sec_code.zfill(4)

                    # 対象の証券コードかチェック
                    if sec_code_4 in code_set and sec_code_4 not in found_docs:
                        found_docs[sec_code_4] = {
                            'docID': doc['docID'],
                            'name': doc.get('filerName', 'Unknown'),
                            'year': doc.get('periodEnd', '')[:4] if doc.get('periodEnd') else '2024'
                        }

        # 全証券コードが見つかったら終了
        if len(found_docs) == len(codes):
            break

        time.sleep(0.1)  # API負荷軽減

    print(f"\n\nFound {len(found_docs)} documents")

    # ダウンロード実行
    print("\nDownloading documents...")
    for code, info in found_docs.items():
        processed += 1
        print(f"[{processed}/{len(found_docs)}] Downloading {code}: {info['name']}")

        if download_document(info['docID'], code, info['name'], info['year']):
            success += 1
            print(f"  Success")
        else:
            print(f"  Failed")

    # 結果表示
    print("\n" + "="*60)
    print("DOWNLOAD SUMMARY")
    print(f"Total codes: {len(codes)}")
    print(f"Found documents: {len(found_docs)}")
    print(f"Downloaded: {success}")
    print(f"Not found: {len(codes) - len(found_docs)}")

    # 見つからなかったコード表示
    not_found = code_set - set(found_docs.keys())
    if not_found:
        print(f"\nNot found codes ({len(not_found)}):")
        for code in list(not_found)[:20]:
            print(f"  {code}")
        if len(not_found) > 20:
            print(f"  ... and {len(not_found)-20} more")

    print(f"\nDownload directory: {DOWNLOAD_DIR}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")