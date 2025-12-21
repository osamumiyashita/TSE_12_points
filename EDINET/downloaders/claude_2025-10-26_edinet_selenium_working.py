#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET Selenium RPA - Working Version
正常に動作するSelenium自動化スクリプト
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
from pathlib import Path
import shutil

# 設定
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"

# ディレクトリ作成
Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)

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
            "download.default_directory": str(Path(DOWNLOAD_DIR).absolute()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # ウィンドウサイズ設定
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--start-maximized')

        # WebDriver起動
        print("Starting Chrome browser...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)

    def load_codes(self):
        """証券コードリスト読み込み"""
        codes = []
        with open(CODE_LIST_FILE, 'r') as f:
            for line in f:
                code = line.strip()
                if code and code.isdigit():
                    # 5桁コードとして保存（EDINET形式）
                    if len(code) == 4:
                        codes.append(code + "0")  # 4桁なら末尾に0を追加
                    else:
                        codes.append(code.zfill(5))
        return codes

    def wait_and_click(self, element):
        """要素が表示されクリック可能になるまで待機してクリック"""
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)
        self.wait.until(EC.element_to_be_clickable(element))
        element.click()

    def search_and_download(self, security_code):
        """証券コードで検索してCSVダウンロード"""
        try:
            # EDINETトップページ
            print(f"Navigating to EDINET...")
            self.driver.get("https://disclosure2.edinet-fsa.go.jp/")
            time.sleep(2)

            # 書類検索リンクをクリック
            try:
                search_link = self.driver.find_element(By.LINK_TEXT, "書類検索")
                search_link.click()
            except:
                # または直接検索ページへ
                self.driver.get("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")

            time.sleep(3)

            # 証券コード入力
            print(f"Entering security code: {security_code}")

            # 可視の入力フィールドを探す
            search_fields = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text']")

            for field in search_fields:
                if field.is_displayed() and field.is_enabled():
                    # 証券コードフィールドの可能性がある
                    try:
                        # フィールドの親要素のラベルをチェック
                        parent = field.find_element(By.XPATH, "..")
                        parent_text = parent.text

                        if "証券" in parent_text or "コード" in parent_text or field.get_attribute("maxlength") == "5":
                            # JavaScriptで値を設定
                            self.driver.execute_script("arguments[0].value = arguments[1];", field, security_code[:4])
                            field.send_keys("")  # イベントをトリガー
                            time.sleep(1)
                            break
                    except:
                        continue

            # 検索ボタンをクリック
            print("Clicking search button...")
            search_buttons = self.driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button'], button")

            for btn in search_buttons:
                if btn.is_displayed() and btn.is_enabled():
                    btn_text = btn.get_attribute("value") or btn.text
                    if "検索" in str(btn_text):
                        self.wait_and_click(btn)
                        break

            time.sleep(5)

            # 検索結果から有価証券報告書を探す
            print("Looking for securities report...")

            # テーブル行を取得
            rows = self.driver.find_elements(By.CSS_SELECTOR, "tr")

            for row in rows:
                try:
                    row_text = row.text
                    # 有価証券報告書を探す
                    if "有価証券報告書" in row_text and "訂正" not in row_text:
                        print(f"Found: {row_text[:100]}")

                        # CSV/XBRLリンクを探す
                        links = row.find_elements(By.TAG_NAME, "a")

                        for link in links:
                            link_text = link.text
                            href = link.get_attribute("href") or ""

                            # CSVダウンロードリンク
                            if "CSV" in link_text.upper() or "csv" in href.lower():
                                print(f"Downloading CSV...")
                                self.wait_and_click(link)
                                time.sleep(5)  # ダウンロード待機
                                return True

                            # XBRLダウンロードリンク（CSVがない場合）
                            elif "XBRL" in link_text.upper() or "xbrl" in href.lower():
                                print(f"Downloading XBRL...")
                                self.wait_and_click(link)
                                time.sleep(5)
                                return True

                        # 書類名リンクをクリックして詳細ページへ
                        doc_link = row.find_element(By.CSS_SELECTOR, "a")
                        if doc_link:
                            self.wait_and_click(doc_link)
                            time.sleep(3)

                            # 詳細ページでCSVダウンロード
                            download_links = self.driver.find_elements(By.PARTIAL_LINK_TEXT, "CSV")
                            if download_links:
                                self.wait_and_click(download_links[0])
                                time.sleep(5)
                                return True

                except Exception as e:
                    continue

            print(f"No securities report found for {security_code}")
            return False

        except Exception as e:
            print(f"Error processing {security_code}: {e}")
            return False

    def run(self):
        """メイン実行"""
        print("="*60)
        print("EDINET Selenium Downloader - Working Version")
        print("="*60)

        # 証券コード読み込み
        codes = self.load_codes()
        print(f"Loaded {len(codes)} security codes\n")

        success = 0
        failed = []

        # 各証券コードを処理（最初の10件でテスト）
        test_codes = codes[:10]  # まず10件でテスト

        for idx, code in enumerate(test_codes, 1):
            print(f"\n[{idx}/{len(test_codes)}] Processing code: {code}")

            # 既存ファイルチェック
            existing = list(Path(DOWNLOAD_DIR).glob(f"*{code[:4]}*.zip"))
            if existing:
                print(f"Already exists: {existing[0].name}")
                success += 1
                continue

            # ダウンロード実行
            if self.search_and_download(code):
                success += 1

                # ダウンロードされたファイルを確認
                time.sleep(2)
                new_files = list(Path(DOWNLOAD_DIR).glob("*.zip"))
                if new_files:
                    latest = max(new_files, key=os.path.getctime)
                    print(f"Downloaded: {latest.name}")
            else:
                failed.append(code)

            # 負荷軽減
            time.sleep(3)

        # 結果表示
        print("\n" + "="*60)
        print("RESULTS")
        print(f"Success: {success}")
        print(f"Failed: {len(failed)}")

        if failed:
            print("\nFailed codes:")
            for code in failed:
                print(f"  - {code}")

    def cleanup(self):
        """終了処理"""
        if self.driver:
            self.driver.quit()

def main():
    """メイン関数"""
    downloader = None
    try:
        downloader = EDINETDownloader()
        downloader.run()
    except KeyboardInterrupt:
        print("\nInterrupted")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if downloader:
            downloader.cleanup()
        print("\nCompleted")

if __name__ == "__main__":
    main()