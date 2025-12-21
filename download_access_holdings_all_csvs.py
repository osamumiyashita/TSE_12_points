#!/usr/bin/env python3
"""
EDINET Access Holdings (7042) 全CSV ダウンローダー
作成日: 2025-12-14
目的: Access Holdings の全ての利用可能なCSVファイルをダウンロード

要件:
- Selenium WebDriver
- Chrome/Chromium ブラウザ
"""

import os
import sys
import time
import logging
import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import zipfile
import shutil

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
except ImportError:
    print("Error: Selenium is required. Install with: pip install selenium")
    sys.exit(1)

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'edinet_download_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)

# 定数
COMPANY_CODE = "7042"
COMPANY_NAME = "Access Holdings"
BASE_EDINET_URL = "https://disclosure2.edinet-fsa.go.jp/"
SEARCH_URL = "https://disclosure2.edinet-fsa.go.jp/WEEE0030.aspx"

# ダウンロード設定
DOWNLOAD_BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads")
DOWNLOAD_DIR = DOWNLOAD_BASE_DIR / "access_holdings_7042" / datetime.now().strftime("%Y%m%d_%H%M%S")
DOWNLOAD_TIMEOUT = 60  # seconds


class AccessHoldingsCSVDownloader:
    """Access Holdings の全CSVファイルをダウンロードするクラス"""

    def __init__(self):
        self.driver = None
        self.download_dir = DOWNLOAD_DIR
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.downloaded_files = []
        self.report_metadata = []

    def setup_driver(self) -> webdriver.Chrome:
        """Chromeドライバーのセットアップ"""
        logger.info("Chromeドライバーをセットアップ中...")

        options = Options()
        # ヘッドレスモードの設定（必要に応じてコメントアウト）
        # options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')

        # ダウンロード設定
        prefs = {
            "download.default_directory": str(self.download_dir),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "plugins.always_open_pdf_externally": True
        }
        options.add_experimental_option("prefs", prefs)

        # ロギング設定を抑制
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        options.add_argument('--log-level=3')

        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(10)

        # ダウンロード動作を有効化
        self.driver.execute_cdp_cmd('Page.setDownloadBehavior', {
            'behavior': 'allow',
            'downloadPath': str(self.download_dir)
        })

        logger.info(f"ダウンロードディレクトリ: {self.download_dir}")
        return self.driver

    def navigate_to_edinet_page(self, url: str):
        """指定されたEDINETページへ移動"""
        logger.info(f"EDINETページへアクセス: {url}")
        self.driver.get(url)
        time.sleep(3)  # ページ読み込み待機

    def search_company(self, company_code: str):
        """会社コードで検索"""
        logger.info(f"会社コード {company_code} で検索中...")

        try:
            # 検索ボックスを探す
            search_box = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "W0018vD_KEYWORD"))
            )
            search_box.clear()
            search_box.send_keys(company_code)
            logger.info(f"検索キーワード入力: {company_code}")

            # 検索ボタンをクリック
            search_button = self.driver.find_element(By.ID, "W0018BTNBTN_SEARCH")
            search_button.click()
            logger.info("検索実行")
            time.sleep(5)  # 検索結果の読み込み待機

            return True

        except Exception as e:
            logger.error(f"検索エラー: {e}")
            return False

    def get_all_document_links(self) -> List[Dict]:
        """全ての書類リンクを取得"""
        logger.info("書類リンクを収集中...")
        documents = []

        try:
            # 書類リンクを取得
            doc_links = self.driver.find_elements(By.CSS_SELECTOR, "a[onclick*='TeishutsuShoruiClick']")
            logger.info(f"見つかった書類数: {len(doc_links)}")

            for idx, link in enumerate(doc_links, 1):
                try:
                    # 親要素（行）を取得
                    row = link.find_element(By.XPATH, "./ancestor::tr")

                    # 書類情報を収集
                    doc_info = {
                        'index': idx,
                        'title': link.text.strip(),
                        'link_element': link,
                        'row_element': row,
                        'submission_date': self._extract_date_from_row(row),
                        'doc_type': self._classify_document_type(link.text.strip()),
                        'csv_links': []
                    }

                    # 同じ行のCSVリンクを探す
                    csv_links = row.find_elements(By.CSS_SELECTOR, "a[onclick*='CsvDownloadClick']")
                    if csv_links:
                        doc_info['has_direct_csv'] = True
                        doc_info['csv_links'] = csv_links
                        logger.info(f"  [{idx}] {doc_info['title']} - 直接CSVリンクあり")
                    else:
                        doc_info['has_direct_csv'] = False
                        logger.info(f"  [{idx}] {doc_info['title']} - 詳細ページ確認必要")

                    documents.append(doc_info)

                except Exception as e:
                    logger.warning(f"書類 {idx} の処理でエラー: {e}")
                    continue

        except Exception as e:
            logger.error(f"書類リンク取得エラー: {e}")

        return documents

    def _extract_date_from_row(self, row_element) -> str:
        """行から提出日を抽出"""
        try:
            # 日付パターンを探す (例: 2024/12/13)
            text = row_element.text
            date_pattern = r'\d{4}/\d{2}/\d{2}'
            matches = re.findall(date_pattern, text)
            if matches:
                return matches[0]
        except:
            pass
        return ""

    def _classify_document_type(self, title: str) -> str:
        """書類タイプを分類"""
        if "有価証券報告書" in title:
            if "訂正" in title:
                return "有価証券報告書_訂正"
            elif "四半期" in title:
                return "四半期報告書"
            elif "半期" in title:
                return "半期報告書"
            else:
                return "有価証券報告書_年次"
        elif "内部統制報告書" in title:
            return "内部統制報告書"
        elif "臨時報告書" in title:
            return "臨時報告書"
        else:
            return "その他"

    def download_csv_from_document(self, doc_info: Dict) -> List[str]:
        """書類からCSVをダウンロード"""
        downloaded = []

        try:
            if doc_info['has_direct_csv']:
                # 直接CSVリンクがある場合
                for csv_link in doc_info['csv_links']:
                    try:
                        logger.info(f"  CSVダウンロード中: {doc_info['title']}")
                        original_files = set(os.listdir(self.download_dir))

                        csv_link.click()

                        # ダウンロード完了待機
                        new_file = self._wait_for_download(original_files)
                        if new_file:
                            # ファイル名を整理
                            new_name = self._rename_downloaded_file(
                                new_file,
                                doc_info['doc_type'],
                                doc_info['submission_date']
                            )
                            downloaded.append(new_name)
                            logger.info(f"    ✓ ダウンロード完了: {new_name}")

                        time.sleep(2)  # 次のダウンロードまで待機

                    except Exception as e:
                        logger.error(f"    ✗ CSVダウンロードエラー: {e}")

            else:
                # 詳細ページへ移動してCSVを探す
                logger.info(f"  詳細ページへ移動: {doc_info['title']}")
                doc_info['link_element'].click()
                time.sleep(3)

                # 詳細ページでCSVリンクを探す
                csv_links = self.driver.find_elements(By.CSS_SELECTOR, "a[onclick*='CsvDownloadClick']")

                if csv_links:
                    for csv_link in csv_links:
                        try:
                            original_files = set(os.listdir(self.download_dir))
                            csv_link.click()

                            new_file = self._wait_for_download(original_files)
                            if new_file:
                                new_name = self._rename_downloaded_file(
                                    new_file,
                                    doc_info['doc_type'],
                                    doc_info['submission_date']
                                )
                                downloaded.append(new_name)
                                logger.info(f"    ✓ ダウンロード完了: {new_name}")

                            time.sleep(2)

                        except Exception as e:
                            logger.error(f"    ✗ CSVダウンロードエラー: {e}")

                # 検索結果ページへ戻る
                self.driver.back()
                time.sleep(3)

        except Exception as e:
            logger.error(f"書類処理エラー: {doc_info['title']} - {e}")

        return downloaded

    def _wait_for_download(self, original_files: set, timeout: int = DOWNLOAD_TIMEOUT) -> Optional[str]:
        """ダウンロード完了を待機"""
        start_time = time.time()

        while time.time() - start_time < timeout:
            current_files = set(os.listdir(self.download_dir))
            new_files = current_files - original_files

            # 一時ファイルを除外
            completed_files = [
                f for f in new_files
                if not (f.endswith('.crdownload') or f.endswith('.tmp'))
            ]

            if completed_files:
                return completed_files[0]

            time.sleep(1)

        logger.warning("ダウンロードタイムアウト")
        return None

    def _rename_downloaded_file(self, filename: str, doc_type: str, date: str) -> str:
        """ダウンロードファイルの名前を整理"""
        try:
            old_path = self.download_dir / filename

            # 日付を整形
            date_str = date.replace('/', '') if date else datetime.now().strftime('%Y%m%d')

            # 新しいファイル名を生成
            if filename.endswith('.zip'):
                new_name = f"{COMPANY_CODE}_{doc_type}_{date_str}.zip"
            else:
                # CSVファイルの場合、元のファイル名の一部を保持
                base_name = Path(filename).stem
                if 'jpcrp' in base_name or 'jpaud' in base_name:
                    # XBRLからのCSVファイル
                    prefix = base_name.split('_')[0] if '_' in base_name else base_name
                    new_name = f"{COMPANY_CODE}_{doc_type}_{date_str}_{prefix}.csv"
                else:
                    new_name = f"{COMPANY_CODE}_{doc_type}_{date_str}.csv"

            new_path = self.download_dir / new_name

            # 重複チェック
            if new_path.exists():
                counter = 1
                stem = new_path.stem
                suffix = new_path.suffix
                while new_path.exists():
                    new_name = f"{stem}_{counter}{suffix}"
                    new_path = self.download_dir / new_name
                    counter += 1

            old_path.rename(new_path)
            return new_name

        except Exception as e:
            logger.error(f"ファイル名変更エラー: {e}")
            return filename

    def extract_zip_files(self):
        """ZIPファイルを解凍してCSVを抽出"""
        logger.info("ZIPファイルの解凍を開始...")

        zip_files = list(self.download_dir.glob("*.zip"))
        logger.info(f"ZIPファイル数: {len(zip_files)}")

        for zip_file in zip_files:
            try:
                extract_dir = self.download_dir / f"extracted_{zip_file.stem}"
                extract_dir.mkdir(exist_ok=True)

                with zipfile.ZipFile(zip_file, 'r') as zf:
                    zf.extractall(extract_dir)
                    logger.info(f"解凍完了: {zip_file.name}")

                # CSVファイルを探す
                csv_files = list(extract_dir.rglob("*.csv"))
                logger.info(f"  見つかったCSVファイル: {len(csv_files)}")

                # 重要なCSVファイルを上位ディレクトリへコピー
                for csv in csv_files:
                    if 'jpcrp030000-asr' in csv.name or any(pattern in csv.name for pattern in ['jpcrp', 'jpaud']):
                        dest = self.download_dir / f"{zip_file.stem}_{csv.name}"
                        shutil.copy2(csv, dest)
                        logger.info(f"  CSVコピー: {csv.name}")

            except Exception as e:
                logger.error(f"ZIP解凍エラー: {zip_file.name} - {e}")

    def save_metadata(self):
        """メタデータをJSONファイルとして保存"""
        metadata = {
            'company_code': COMPANY_CODE,
            'company_name': COMPANY_NAME,
            'download_date': datetime.now().isoformat(),
            'download_directory': str(self.download_dir),
            'total_files': len(list(self.download_dir.glob("*"))),
            'csv_files': [str(f.name) for f in self.download_dir.glob("*.csv")],
            'zip_files': [str(f.name) for f in self.download_dir.glob("*.zip")],
            'report_metadata': self.report_metadata
        }

        metadata_file = self.download_dir / "download_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        logger.info(f"メタデータ保存: {metadata_file}")

    def run(self):
        """メイン実行処理"""
        logger.info("=" * 60)
        logger.info(f"Access Holdings ({COMPANY_CODE}) CSV ダウンロード開始")
        logger.info("=" * 60)

        try:
            # ドライバーセットアップ
            self.setup_driver()

            # URLから直接アクセスする方法
            direct_url = "https://disclosure2.edinet-fsa.go.jp/WEEE0030.aspx?bXVsPTcwNDImY3RmPW9mZiZmbHM9b24mbHByPW9mZiZycHI9b2ZmJm90aD1vZmYmeWVyPSZtb249JnBmcz03JnNlcj0xJnBhZz0xJnNvcj0y"
            self.navigate_to_edinet_page(direct_url)

            # 検索方法（代替）
            # self.navigate_to_edinet_page(SEARCH_URL)
            # if not self.search_company(COMPANY_CODE):
            #     logger.error("検索に失敗しました")
            #     return

            # 全書類リンクを取得
            documents = self.get_all_document_links()

            if not documents:
                logger.warning("書類が見つかりませんでした")
                return

            logger.info(f"\n{'=' * 40}")
            logger.info(f"ダウンロード対象: {len(documents)} 件")
            logger.info(f"{'=' * 40}")

            # 各書類からCSVをダウンロード
            total_downloaded = 0
            for doc in documents:
                logger.info(f"\n[{doc['index']}/{len(documents)}] 処理中: {doc['title']}")

                downloaded = self.download_csv_from_document(doc)
                if downloaded:
                    total_downloaded += len(downloaded)
                    self.downloaded_files.extend(downloaded)

                    # メタデータ記録
                    self.report_metadata.append({
                        'title': doc['title'],
                        'type': doc['doc_type'],
                        'date': doc['submission_date'],
                        'files': downloaded
                    })

            # ZIPファイルを解凍
            self.extract_zip_files()

            # メタデータ保存
            self.save_metadata()

            # 結果サマリー
            logger.info("\n" + "=" * 60)
            logger.info("ダウンロード完了サマリー")
            logger.info("=" * 60)
            logger.info(f"処理した書類数: {len(documents)}")
            logger.info(f"ダウンロードしたファイル数: {total_downloaded}")
            logger.info(f"保存先: {self.download_dir}")

            # ファイルリスト表示
            all_files = list(self.download_dir.glob("*"))
            csv_files = [f for f in all_files if f.suffix == '.csv']
            zip_files = [f for f in all_files if f.suffix == '.zip']

            logger.info(f"\nCSVファイル ({len(csv_files)} 件):")
            for csv in csv_files[:10]:  # 最初の10件を表示
                size_mb = csv.stat().st_size / (1024 * 1024)
                logger.info(f"  - {csv.name} ({size_mb:.2f} MB)")
            if len(csv_files) > 10:
                logger.info(f"  ... 他 {len(csv_files) - 10} 件")

            logger.info(f"\nZIPファイル ({len(zip_files)} 件):")
            for zip_file in zip_files[:5]:
                size_mb = zip_file.stat().st_size / (1024 * 1024)
                logger.info(f"  - {zip_file.name} ({size_mb:.2f} MB)")

        except Exception as e:
            logger.error(f"実行エラー: {e}", exc_info=True)

        finally:
            if self.driver:
                try:
                    self.driver.quit()
                    logger.info("ブラウザを終了しました")
                except:
                    pass


def main():
    """メイン関数"""
    downloader = AccessHoldingsCSVDownloader()
    downloader.run()


if __name__ == "__main__":
    main()