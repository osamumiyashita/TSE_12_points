#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET 有価証券報告書 ロバスト版ダウンローダー
Robust version with better error handling and mapping
"""

import requests
import pandas as pd
import time
import os
import zipfile
from pathlib import Path
from datetime import datetime, timedelta
import logging

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 設定
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"

# ディレクトリ作成
Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)

def load_security_codes():
    """証券コードリスト読み込み"""
    logger.info("Loading security codes...")
    codes = []
    with open(CODE_LIST_FILE, 'r') as f:
        for line in f:
            code = line.strip()
            if code and code.isdigit():
                codes.append(code.zfill(4))
    logger.info(f"Loaded {len(codes)} codes")
    return codes

def get_edinet_mapping():
    """EDINETコードマッピング取得（Pandas版）"""
    logger.info("Getting EDINET code mapping...")

    url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelist"
    response = requests.get(url)

    if response.status_code != 200:
        logger.error("Failed to get EDINET code list")
        return {}

    # CSVを保存
    csv_file = "edinet_codelist.csv"
    with open(csv_file, 'wb') as f:
        f.write(response.content)

    # Pandasで読み込み（エラーハンドリング付き）
    df = None
    for encoding in ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig']:
        try:
            df = pd.read_csv(csv_file, encoding=encoding, encoding_errors='ignore')
            break
        except:
            continue

    if df is None:
        # 最後の手段: バイナリで読んでデコード
        try:
            with open(csv_file, 'rb') as f:
                content = f.read()
            # エラーを無視してデコード
            text = content.decode('cp932', errors='ignore')
            # 一時ファイルに書き込み
            with open('temp_clean.csv', 'w', encoding='utf-8') as f:
                f.write(text)
            df = pd.read_csv('temp_clean.csv')
            os.remove('temp_clean.csv')
        except Exception as e:
            logger.error(f"Failed to read CSV: {e}")
            return {}

    # マッピング作成
    mapping = {}
    for _, row in df.iterrows():
        if pd.notna(row.get('証券コード')):
            try:
                sec_code = str(int(row['証券コード'])).zfill(4)
                mapping[sec_code] = {
                    'edinet_code': row['EDINETコード'],
                    'name': row['提出者名']
                }
            except:
                continue

    logger.info(f"Mapped {len(mapping)} companies")

    # マッピングを保存
    mapping_df = pd.DataFrame.from_dict(mapping, orient='index')
    mapping_df.to_csv(Path(DOWNLOAD_DIR) / 'edinet_mapping.csv', encoding='utf-8-sig')

    return mapping

def search_and_download(code, edinet_info):
    """有価証券報告書を検索してダウンロード"""
    edinet_code = edinet_info['edinet_code']
    company_name = edinet_info['name']

    logger.info(f"Processing {code}: {company_name}")

    # 最新有報を検索（過去365日）
    for days_ago in range(0, 365, 30):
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

                # 該当企業の有報を探す
                for doc in data.get('results', []):
                    if (doc.get('edinetCode') == edinet_code and
                        doc.get('docTypeCode') == '120'):  # 有価証券報告書

                        # ダウンロード処理
                        doc_id = doc['docID']
                        year = doc.get('periodEnd', '')[:4] if doc.get('periodEnd') else '2024'

                        # ファイル名生成
                        safe_name = "".join(c for c in company_name if c not in r'<>:"/\|?*')
                        filename = f"{code}_{safe_name}_{year}_有価証券報告書.zip"
                        filepath = Path(DOWNLOAD_DIR) / filename

                        # 既存チェック
                        if filepath.exists():
                            logger.info(f"  Already exists: {filename}")
                            return True

                        # ダウンロード（CSV優先）
                        for doc_type in [5, 1]:  # 5:CSV, 1:XBRL
                            download_url = f"https://disclosure2.edinet-fsa.go.jp/api/v2/documents/{doc_id}"
                            dl_params = {'type': doc_type}

                            dl_response = requests.get(download_url, params=dl_params, stream=True)
                            if dl_response.status_code == 200:
                                # ダウンロード
                                with open(filepath, 'wb') as f:
                                    for chunk in dl_response.iter_content(chunk_size=8192):
                                        f.write(chunk)

                                # ZIP検証
                                try:
                                    with zipfile.ZipFile(filepath, 'r') as zf:
                                        if zf.testzip() is None:
                                            logger.info(f"  Downloaded: {filename}")
                                            return True
                                except:
                                    filepath.unlink(missing_ok=True)
                                    continue

                            time.sleep(0.5)

                        return False  # ダウンロード失敗

                time.sleep(0.5)

        except Exception as e:
            logger.error(f"  Error: {e}")
            continue

    logger.warning(f"  No report found for {code}")
    return False

def main():
    """メイン処理"""
    logger.info("="*60)
    logger.info("EDINET Securities Report Bulk Download")
    logger.info("="*60)

    # 証券コード読み込み
    codes = load_security_codes()

    # EDINETマッピング取得
    mapping = get_edinet_mapping()

    if not mapping:
        logger.error("Failed to get EDINET mapping")
        return

    # 処理統計
    success = 0
    failed = []
    not_found = []

    # 各企業処理
    for idx, code in enumerate(codes, 1):
        logger.info(f"\n[{idx}/{len(codes)}] Processing code: {code}")

        if code not in mapping:
            logger.warning(f"  No EDINET code for {code}")
            not_found.append(code)
            continue

        if search_and_download(code, mapping[code]):
            success += 1
        else:
            failed.append(f"{code} - {mapping[code]['name']}")

    # 結果表示
    logger.info("\n" + "="*60)
    logger.info("DOWNLOAD SUMMARY")
    logger.info(f"Success: {success} files")
    logger.info(f"Failed: {len(failed)} files")
    logger.info(f"Not found: {len(not_found)} codes")

    # 失敗リスト表示
    if failed:
        logger.info("\nFailed downloads:")
        for f in failed[:10]:
            logger.info(f"  - {f}")
        if len(failed) > 10:
            logger.info(f"  ... and {len(failed)-10} more")

    # レポート生成
    report = {
        'timestamp': datetime.now().isoformat(),
        'total_codes': len(codes),
        'success': success,
        'failed': len(failed),
        'not_found': len(not_found)
    }

    report_file = Path(DOWNLOAD_DIR) / f"download_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(f"EDINET Download Report\n")
        f.write(f"="*40 + "\n")
        f.write(f"Date: {report['timestamp']}\n")
        f.write(f"Total codes: {report['total_codes']}\n")
        f.write(f"Success: {report['success']}\n")
        f.write(f"Failed: {report['failed']}\n")
        f.write(f"Not found: {report['not_found']}\n")

    logger.info(f"\nReport saved to: {report_file}")
    logger.info(f"Download directory: {DOWNLOAD_DIR}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nProcess interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)