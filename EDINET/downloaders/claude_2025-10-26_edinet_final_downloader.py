#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET 有価証券報告書 自動ダウンロード - Final Version
証券コードから自動でCSVをダウンロードして適切な名前でリネーム
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import shutil
from pathlib import Path
from datetime import datetime
import re

# 設定
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"
TEMP_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\temp"

# ディレクトリ作成
Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(TEMP_DIR).mkdir(parents=True, exist_ok=True)

class EDINETDownloader:
    def __init__(self):
        """初期化"""
        self.driver = None
        self.wait = None
        self.setup_driver()

    def setup_driver(self):
        """Chrome WebDriver設定"""
        chrome_options = Options()

        # ダウンロード設定
        prefs = {
            "download.default_directory": str(Path(TEMP_DIR).absolute()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # ウィンドウサイズ
        chrome_options.add_argument('--window-size=1920,1080')

        # WebDriver起動
        print("Starting Chrome browser...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 15)

    def search_and_download(self, security_code):
        """
        EDINETで証券コードを検索してCSVダウンロード

        Args:
            security_code: 証券コード（例: "2164"）

        Returns:
            tuple: (success: bool, company_name: str, year_end: str, edinet_code: str)
        """
        try:
            # EDINET書類検索ページへ
            print(f"\n[{security_code}] Navigating to EDINET...")
            self.driver.get("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
            time.sleep(3)

            # 証券コード入力
            print(f"[{security_code}] Entering security code...")

            # 証券コード入力欄を探す - EDINETの具体的な要素を探す
            code_input = None

            # 全てのinput要素を確認
            inputs = self.driver.find_elements(By.TAG_NAME, "input")

            for inp in inputs:
                # 可視で有効な入力欄を探す
                if inp.get_attribute("type") == "text" and inp.is_displayed() and inp.is_enabled():
                    # name属性を確認
                    name = inp.get_attribute("name") or ""
                    id_attr = inp.get_attribute("id") or ""

                    # 証券コード欄の可能性が高い要素
                    # EDINETでは通常 "vW_SYOKENCODE" のような名前
                    if "SYOKEN" in name.upper() or "SYOKEN" in id_attr.upper():
                        code_input = inp
                        print(f"[{security_code}] Found input by SYOKEN name/id")
                        break

                    # または最初の有効なテキスト入力欄（通常は証券コード欄）
                    if not code_input and inp.get_attribute("maxlength") != "9999":  # 9999は別の用途の可能性
                        code_input = inp

            if code_input:
                # JavaScriptで直接値を設定（より確実）
                self.driver.execute_script("arguments[0].value = '';", code_input)
                code_input.click()
                code_input.send_keys(security_code)
                time.sleep(1)
                print(f"[{security_code}] Code entered successfully")
            else:
                print(f"[{security_code}] ERROR: Cannot find security code input")
                return False, "", "", ""

            # 期間を「全期間」に設定
            print(f"[{security_code}] Setting period to '全期間'...")
            try:
                # selectタグを全て探す
                selects = self.driver.find_elements(By.TAG_NAME, "select")

                for sel in selects:
                    if sel.is_displayed():
                        select_obj = Select(sel)
                        # オプションのテキストを確認
                        for option in select_obj.options:
                            if "全期間" in option.text:
                                print(f"[{security_code}] Found '全期間' option")
                                select_obj.select_by_visible_text(option.text)
                                time.sleep(1)
                                break
                        # 全期間が見つかったら外側のループも抜ける
                        if any("全期間" in opt.text for opt in select_obj.options):
                            break
            except Exception as e:
                print(f"[{security_code}] Note: Could not set period dropdown (may be default)")

            # 検索ボタンをクリック
            print(f"[{security_code}] Clicking search button...")
            search_button = None

            # 検索ボタンを探す
            buttons = self.driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
            for btn in buttons:
                value = btn.get_attribute("value") or ""
                if "検索" in value:
                    search_button = btn
                    break

            if search_button:
                search_button.click()
                time.sleep(5)
            else:
                print(f"[{security_code}] ERROR: Cannot find search button")
                return False, "", "", ""

            # 検索結果から最新の有価証券報告書を探す
            print(f"[{security_code}] Looking for latest 有価証券報告書...")

            rows = self.driver.find_elements(By.TAG_NAME, "tr")

            company_name = ""
            year_end = ""
            edinet_code = ""
            csv_downloaded = False

            for row in rows:
                try:
                    row_text = row.text

                    # 有価証券報告書を探す（訂正版は除く）
                    if "有価証券報告書" in row_text and "訂正" not in row_text:
                        print(f"[{security_code}] Found: {row_text[:80]}")

                        # 企業名と期末日を抽出
                        cells = row.find_elements(By.TAG_NAME, "td")

                        # EDINETコードと企業名を抽出
                        edinet_code = ""
                        if len(cells) > 3:
                            # EDINETのテーブル構造から情報を取得
                            for cell in cells:
                                cell_text = cell.text.strip()
                                # EDINETコード (E05716のようなパターン)
                                if re.match(r'^E\d{5}$', cell_text):
                                    edinet_code = cell_text
                                    break

                        # 企業名を抽出（通常は提出者名の列）
                        if len(cells) > 2:
                            company_name = cells[2].text.strip()
                            # 改行や余分な空白を削除
                            company_name = company_name.replace("\n", "").replace("\r", "")
                            company_name = re.sub(r'\s+', '', company_name)  # 全ての空白を削除

                            # 長すぎる場合は最初の20文字に制限
                            if len(company_name) > 20:
                                company_name = company_name[:20]

                        # 期末日を抽出 - 書類タイトルから
                        title_match = re.search(r'(\d{4})/(\d{1,2})/(\d{1,2})', row_text)
                        if title_match:
                            year = title_match.group(1)
                            month = title_match.group(2).zfill(2)
                            year_end = f"{year}-{month}"
                        else:
                            # 代替パターン: 2023/09/01-2024/08/31 のような期間表記
                            period_match = re.search(r'(\d{4})/(\d{1,2})/\d{1,2}[^\d]+(\d{4})/(\d{1,2})/\d{1,2}', row_text)
                            if period_match:
                                # 終了年月を使用
                                year = period_match.group(3)
                                month = period_match.group(4).zfill(2)
                                year_end = f"{year}-{month}"

                        # CSVボタンを探してクリック
                        csv_links = row.find_elements(By.PARTIAL_LINK_TEXT, "CSV")
                        if not csv_links:
                            csv_links = row.find_elements(By.XPATH, ".//a[contains(text(), 'CSV')]")

                        if csv_links:
                            print(f"[{security_code}] Clicking CSV download...")
                            csv_links[0].click()
                            time.sleep(10)  # ダウンロード待機を長めに
                            csv_downloaded = True
                            break
                        else:
                            # XBRLを試す
                            xbrl_links = row.find_elements(By.PARTIAL_LINK_TEXT, "XBRL")
                            if xbrl_links:
                                print(f"[{security_code}] CSV not found, downloading XBRL...")
                                xbrl_links[0].click()
                                time.sleep(5)
                                csv_downloaded = True
                                break

                except Exception as e:
                    continue

            if csv_downloaded:
                print(f"[{security_code}] Download completed")
                return True, company_name, year_end, edinet_code
            else:
                print(f"[{security_code}] No 有価証券報告書 found")
                return False, "", "", ""

        except Exception as e:
            print(f"[{security_code}] ERROR: {e}")
            return False, "", "", ""

    def rename_downloaded_file(self, security_code, company_name, year_end, edinet_code):
        """
        ダウンロードしたファイルをリネーム

        Args:
            security_code: 証券コード
            company_name: 企業名 (not used anymore)
            year_end: 期末（YYYY-MM形式）
            edinet_code: EDINETコード（E#####形式）
        """
        try:
            # 複数の場所からZIPファイルを探す
            search_dirs = [
                Path(TEMP_DIR),
                Path(DOWNLOAD_DIR),
                Path.home() / "Downloads",
                Path(r"C:\Users\宮下修\Downloads") if Path(r"C:\Users\宮下修\Downloads").exists() else None
            ]

            all_zip_files = []
            for dir_path in search_dirs:
                if dir_path and dir_path.exists():
                    # ZIPファイルとXBRLファイルを探す
                    zip_files = list(dir_path.glob("*.zip"))
                    xbrl_files = list(dir_path.glob("*.xbrl"))
                    all_zip_files.extend(zip_files)
                    # XBRLファイルがあればそれも含める
                    all_zip_files.extend(xbrl_files)

            if not all_zip_files:
                print(f"[{security_code}] No ZIP/XBRL file found in any directory")
                print(f"  Searched: {[str(d) for d in search_dirs if d]}")
                return False

            # 最新のファイルを使用
            temp_files = all_zip_files

            # 最新のファイル
            latest_file = max(temp_files, key=os.path.getctime)

            # 新しいファイル名を生成
            # フォーマット: code_EDINETcode_yuho_YYYY-MM.zip
            # EDINETコードがない場合は "UNKNOWN" を使用
            if not edinet_code:
                edinet_code = "UNKNOWN"

            if not year_end:
                year_end = datetime.now().strftime("%Y-%m")

            new_filename = f"{security_code}_{edinet_code}_yuho_{year_end}.zip"
            new_path = Path(DOWNLOAD_DIR) / new_filename

            # 既存のファイルがある場合は上書きしない
            if new_path.exists():
                print(f"[{security_code}] File already exists: {new_filename}")
                # 元のファイルを削除
                if latest_file != new_path:
                    latest_file.unlink()
                return True

            # ファイルを移動またはコピー
            try:
                shutil.move(str(latest_file), str(new_path))
            except:
                # moveが失敗した場合はcopyを試す
                shutil.copy2(str(latest_file), str(new_path))
                latest_file.unlink()  # 元ファイルを削除

            print(f"[{security_code}] Saved as: {new_filename}")

            return True

        except Exception as e:
            print(f"[{security_code}] Error renaming file: {e}")
            return False

    def process_all_codes(self):
        """全証券コードを処理"""
        # コードリスト読み込み
        codes = []
        with open(CODE_LIST_FILE, 'r') as f:
            for line in f:
                code = line.strip()
                if code and code.isdigit():
                    codes.append(code.zfill(4))

        print(f"\n{'='*60}")
        print(f"Processing {len(codes)} security codes")
        print(f"{'='*60}")

        success_count = 0
        failed_codes = []

        # 各コードを処理
        for idx, code in enumerate(codes, 1):
            print(f"\n--- [{idx}/{len(codes)}] Processing {code} ---")

            # 既存ファイルチェック
            existing = list(Path(DOWNLOAD_DIR).glob(f"{code}_*_yuho_*.zip"))
            if existing:
                print(f"[{code}] Already exists: {existing[0].name}")
                success_count += 1
                continue

            # 検索とダウンロード
            success, company_name, year_end, edinet_code = self.search_and_download(code)

            if success:
                # ファイルをリネーム
                if self.rename_downloaded_file(code, company_name, year_end, edinet_code):
                    success_count += 1
                else:
                    failed_codes.append(code)
            else:
                failed_codes.append(code)

            # 負荷軽減のため待機
            time.sleep(2)

            # 10件ごとに進捗表示
            if idx % 10 == 0:
                print(f"\n*** Progress: {idx}/{len(codes)} - Success: {success_count} ***\n")

        # 最終結果
        print(f"\n{'='*60}")
        print(f"FINAL RESULTS")
        print(f"{'='*60}")
        print(f"Total: {len(codes)}")
        print(f"Success: {success_count}")
        print(f"Failed: {len(failed_codes)}")

        if failed_codes:
            print(f"\nFailed codes:")
            for code in failed_codes[:20]:
                print(f"  - {code}")
            if len(failed_codes) > 20:
                print(f"  ... and {len(failed_codes)-20} more")

    def cleanup(self):
        """終了処理"""
        if self.driver:
            self.driver.quit()
            print("Browser closed")

def main():
    """メイン関数"""
    downloader = None
    try:
        downloader = EDINETDownloader()

        # テストモード（1件だけ処理）
        test_mode = False  # 本番モード: 全コードを処理

        if test_mode:
            # テスト用: 1つのコードでテスト
            print("\n=== TEST MODE ===")
            test_code = "2164"
            success, company_name, year_end, edinet_code = downloader.search_and_download(test_code)
            if success:
                downloader.rename_downloaded_file(test_code, company_name, year_end, edinet_code)
        else:
            # 本番: 全コードを処理
            downloader.process_all_codes()

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if downloader:
            downloader.cleanup()
        print(f"\nDownload directory: {DOWNLOAD_DIR}")

if __name__ == "__main__":
    main()