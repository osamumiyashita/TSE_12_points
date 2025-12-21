#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET 有価証券報告書 CSV一括ダウンロードシステム
Created: 2025-10-26
Author: Claude

証券コードリストから最新の有価証券報告書をCSV形式でダウンロード
"""

import requests
import pandas as pd
import json
import time
import zipfile
import shutil
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('edinet_download.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EDINETBulkDownloader:
    """EDINET有価証券報告書一括ダウンローダー"""

    def __init__(self, api_key: str = None):
        """
        初期化

        Args:
            api_key: EDINET APIキー（オプション）
        """
        self.api_key = api_key
        self.base_url = "https://disclosure2.edinet-fsa.go.jp/api/v2"
        self.download_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip")
        self.download_dir.mkdir(parents=True, exist_ok=True)

        # EDINETコードマッピングキャッシュ
        self.edinet_mapping = {}

    def load_security_codes(self, csv_path: str) -> List[str]:
        """
        証券コードリストを読み込み

        Args:
            csv_path: CSVファイルパス

        Returns:
            証券コードのリスト
        """
        logger.info(f"証券コードリストを読み込み: {csv_path}")

        # CSVを読み込み（ヘッダーなしの単一列と仮定）
        codes = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            for line in f:
                code = line.strip()
                if code and code.isdigit():
                    # 4桁に整形
                    codes.append(code.zfill(4))

        logger.info(f"読み込み完了: {len(codes)}件の証券コード")
        return codes

    def get_edinet_code_mapping(self) -> Dict[str, Dict]:
        """
        EDINETコードリストを取得して証券コード→EDINETコードのマッピングを作成

        Returns:
            マッピング辞書 {証券コード: {EDINETコード, 企業名, ...}}
        """
        if self.edinet_mapping:
            return self.edinet_mapping

        logger.info("EDINETコードリストを取得中...")

        url = f"{self.base_url}/documents/codelist"

        try:
            response = requests.get(url)
            if response.status_code == 200:
                # 一時ファイルに保存
                temp_csv = "temp_edinet_codelist.csv"
                with open(temp_csv, 'wb') as f:
                    f.write(response.content)

                # DataFrameとして読み込み（Shift-JIS encoding）
                df = pd.read_csv(temp_csv, encoding='cp932')

                # マッピング作成
                for _, row in df.iterrows():
                    if pd.notna(row.get('証券コード')):
                        sec_code = str(int(row['証券コード'])).zfill(4)
                        self.edinet_mapping[sec_code] = {
                            'edinet_code': row['EDINETコード'],
                            'company_name': row['提出者名'],
                            'company_name_en': row.get('提出者名（英字）', ''),
                            'corporate_number': row.get('提出者法人番号', '')
                        }

                # 一時ファイル削除
                os.remove(temp_csv)

                logger.info(f"マッピング作成完了: {len(self.edinet_mapping)}社")

                # マッピングをCSVとして保存
                mapping_df = pd.DataFrame.from_dict(self.edinet_mapping, orient='index')
                mapping_df.index.name = '証券コード'
                mapping_df.to_csv(self.download_dir / 'edinet_mapping.csv', encoding='utf-8-sig')

        except Exception as e:
            logger.error(f"EDINETコードリスト取得エラー: {e}")

        return self.edinet_mapping

    def search_latest_yuho(self, security_code: str, edinet_info: Dict) -> Optional[Dict]:
        """
        特定企業の最新有価証券報告書を検索

        Args:
            security_code: 証券コード
            edinet_info: EDINET情報（EDINETコード、企業名など）

        Returns:
            最新の有報情報
        """
        edinet_code = edinet_info['edinet_code']
        company_name = edinet_info['company_name']

        # 過去1年間を30日ずつ検索
        end_date = datetime.now()
        found_docs = []

        for days_ago in range(0, 365, 30):
            search_date = end_date - timedelta(days=days_ago)

            params = {
                'date': search_date.strftime('%Y-%m-%d'),
                'type': 2  # 有価証券報告書
            }

            if self.api_key:
                params['Subscription-Key'] = self.api_key

            try:
                url = f"{self.base_url}/documents.json"
                response = requests.get(url, params=params)

                if response.status_code == 200:
                    data = response.json()

                    if data['metadata']['resultset']['count'] > 0:
                        for doc in data['results']:
                            # EDINETコードと書類タイプをチェック
                            if (doc.get('edinetCode') == edinet_code and
                                doc.get('ordinanceCode') == '010' and
                                doc.get('formCode') == '030000' and
                                doc.get('docTypeCode') == '120'):  # 有価証券報告書

                                found_docs.append(doc)

                time.sleep(0.5)  # API負荷軽減

            except Exception as e:
                logger.warning(f"検索エラー [{security_code}] {company_name}: {e}")

        # 最新の書類を返す
        if found_docs:
            latest = max(found_docs, key=lambda x: x['submitDateTime'])
            latest['security_code'] = security_code
            latest['company_name'] = company_name
            return latest

        return None

    def download_csv_zip(self, doc_info: Dict) -> bool:
        """
        CSV形式のZIPファイルをダウンロード

        Args:
            doc_info: ドキュメント情報

        Returns:
            成功: True, 失敗: False
        """
        doc_id = doc_info['docID']
        security_code = doc_info['security_code']
        company_name = doc_info['company_name']

        # 期末日から年度を取得
        period_end = doc_info.get('periodEnd', '')
        year = period_end[:4] if period_end else datetime.now().strftime('%Y')

        # ファイル名生成（Windowsファイル名禁止文字を除去）
        safe_name = "".join(c for c in company_name if c not in r'<>:"/\|?*')
        filename = f"{security_code}_{safe_name}_{year}_有価証券報告書.zip"
        filepath = self.download_dir / filename

        # 既存ファイルチェック
        if filepath.exists():
            logger.info(f"  ✓ 既存: {filename}")
            return True

        # ダウンロード試行（CSV優先、次にXBRL）
        for doc_type, type_name in [(5, 'CSV'), (1, 'XBRL')]:
            url = f"{self.base_url}/documents/{doc_id}"
            params = {'type': doc_type}

            if self.api_key:
                params['Subscription-Key'] = self.api_key

            try:
                logger.info(f"  ダウンロード中 ({type_name}): {filename}")

                response = requests.get(url, params=params, stream=True)

                if response.status_code == 200:
                    # Content-Type確認
                    content_type = response.headers.get('Content-Type', '')
                    if 'application/zip' not in content_type and doc_type == 5:
                        # CSVが利用不可の場合、XBRLを試行
                        continue

                    # 一時ファイルに保存
                    temp_path = filepath.with_suffix('.tmp')
                    with open(temp_path, 'wb') as f:
                        shutil.copyfileobj(response.raw, f)

                    # ZIP検証
                    try:
                        with zipfile.ZipFile(temp_path, 'r') as zf:
                            if zf.testzip() is None:
                                # 正式ファイルに移動
                                temp_path.rename(filepath)
                                logger.info(f"  ✓ 完了 ({type_name}): {filename}")
                                return True
                    except:
                        temp_path.unlink(missing_ok=True)

            except Exception as e:
                logger.error(f"  ✗ ダウンロードエラー: {e}")

            time.sleep(0.5)

        logger.warning(f"  ✗ 失敗: {filename}")
        return False

    def run(self, code_list_path: str, max_workers: int = 3):
        """
        一括ダウンロード実行

        Args:
            code_list_path: 証券コードリストのCSVパス
            max_workers: 並列ダウンロード数
        """
        logger.info("="*60)
        logger.info("EDINET有価証券報告書一括ダウンロード開始")
        logger.info("="*60)

        # Step 1: 証券コードリスト読み込み
        security_codes = self.load_security_codes(code_list_path)

        # Step 2: EDINETコードマッピング取得
        edinet_mapping = self.get_edinet_code_mapping()

        # マッピングできた証券コードのみ処理
        valid_codes = []
        for code in security_codes:
            if code in edinet_mapping:
                valid_codes.append(code)
            else:
                logger.warning(f"EDINETコード不明: {code}")

        logger.info(f"処理対象: {len(valid_codes)}社 / {len(security_codes)}社")

        # Step 3: 最新有報検索
        logger.info("\n最新有価証券報告書を検索中...")

        doc_list = []
        for idx, code in enumerate(valid_codes, 1):
            logger.info(f"[{idx}/{len(valid_codes)}] 検索中: {code} - {edinet_mapping[code]['company_name']}")

            doc_info = self.search_latest_yuho(code, edinet_mapping[code])
            if doc_info:
                doc_list.append(doc_info)
            else:
                logger.warning(f"  有報なし: {code} - {edinet_mapping[code]['company_name']}")

        logger.info(f"\n検索完了: {len(doc_list)}件の有報を発見")

        # 検索結果を保存
        if doc_list:
            search_results = pd.DataFrame(doc_list)
            search_results.to_csv(
                self.download_dir / f'search_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
                index=False,
                encoding='utf-8-sig'
            )

        # Step 4: ダウンロード実行
        if not doc_list:
            logger.warning("ダウンロード対象なし")
            return

        logger.info(f"\n📥 ダウンロード開始: {len(doc_list)}件")

        success_count = 0
        failed_list = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.download_csv_zip, doc): doc
                for doc in doc_list
            }

            for future in as_completed(futures):
                doc = futures[future]
                if future.result():
                    success_count += 1
                else:
                    failed_list.append(doc['company_name'])

        # 結果サマリー
        logger.info("\n" + "="*60)
        logger.info("📊 ダウンロード完了")
        logger.info(f"  成功: {success_count}件")
        logger.info(f"  失敗: {len(failed_list)}件")

        if failed_list:
            logger.info("\n失敗した企業:")
            for company in failed_list:
                logger.info(f"  - {company}")

        # 完了レポート生成
        self.generate_report()

    def generate_report(self):
        """ダウンロード完了レポートを生成"""

        zip_files = list(self.download_dir.glob("*.zip"))

        if not zip_files:
            logger.info("ダウンロードファイルなし")
            return

        file_info = []
        for zip_file in zip_files:
            parts = zip_file.stem.split('_')
            if len(parts) >= 3:
                file_info.append({
                    '証券コード': parts[0],
                    '企業名': parts[1] if len(parts) > 1 else '',
                    '年度': parts[2] if len(parts) > 2 else '',
                    'ファイルサイズ(MB)': round(zip_file.stat().st_size / (1024*1024), 2),
                    'ファイル名': zip_file.name,
                    '更新日時': datetime.fromtimestamp(zip_file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                })

        df_report = pd.DataFrame(file_info)

        # 統計情報
        logger.info("\n📊 ダウンロード統計")
        logger.info(f"  総ファイル数: {len(df_report)}")
        logger.info(f"  総容量: {df_report['ファイルサイズ(MB)'].sum():.1f} MB")
        logger.info(f"  平均サイズ: {df_report['ファイルサイズ(MB)'].mean():.1f} MB")

        # レポート保存
        report_path = self.download_dir / f'download_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        df_report.to_csv(report_path, index=False, encoding='utf-8-sig')
        logger.info(f"\n💾 レポート保存: {report_path}")


def main():
    """メイン実行関数"""

    # 設定
    CODE_LIST_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
    API_KEY = None  # 必要に応じてAPIキーを設定
    MAX_WORKERS = 3  # 並列ダウンロード数

    # ダウンローダー初期化
    downloader = EDINETBulkDownloader(api_key=API_KEY)

    # 実行
    try:
        downloader.run(CODE_LIST_PATH, max_workers=MAX_WORKERS)
        logger.info("\n✅ 全処理完了")
    except KeyboardInterrupt:
        logger.info("\n⚠️ ユーザーによる中断")
    except Exception as e:
        logger.error(f"\n❌ エラー: {e}", exc_info=True)


if __name__ == "__main__":
    main()