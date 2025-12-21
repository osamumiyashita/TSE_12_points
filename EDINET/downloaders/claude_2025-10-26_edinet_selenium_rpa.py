#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET RPA Selenium Web Scraper
Webブラウザを自動操作してEDINETから有価証券報告書CSVをダウンロード
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import os
from pathlib import Path
from datetime import datetime
import shutil

# 設定
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"
TEMP_DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\temp"

# ディレクトリ作成
Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(TEMP_DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)

class EDINETScraper:
    def __init__(self):
        """初期化"""
        self.driver = None
        self.wait = None
        self.setup_driver()

    def setup_driver(self):
        """Chrome WebDriverのセットアップ"""
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager

        chrome_options = Options()

        # ダウンロード設定
        prefs = {
            "download.default_directory": TEMP_DOWNLOAD_DIR,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # ヘッドレスモードは使わない（ダウンロードの問題を避けるため）
        # chrome_options.add_argument('--headless')

        # その他の設定
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')

        # WebDriver起動 (WebDriverManagerで自動インストール)
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)

    def load_security_codes(self):
        """証券コードリストを読み込み"""
        codes = []
        with open(CODE_LIST_FILE, 'r') as f:
            for line in f:
                code = line.strip()
                if code and code.isdigit():
                    codes.append(code.zfill(4))
        return codes

    def search_edinet(self, security_code):
        """EDINETで証券コードを検索"""
        try:
            # EDINET書類検索ページへ移動
            url = "https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx"
            self.driver.get(url)
            time.sleep(3)

            # 証券コード入力欄を探す
            # 複数の可能なセレクターを試す
            search_selectors = [
                "input[name*='SYOKEN']",
                "input[name*='vW_SYOKENCODE']",
                "input[id*='SYOKEN']",
                "#vW_SYOKENCODE_MPAGE",
                "input.AttributeTextBoxAJAX",
                "input[placeholder*='証券']"
            ]

            search_box = None
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if search_box.is_displayed():
                        break
                except:
                    continue

            if not search_box:
                # XPathで試す
                try:
                    search_box = self.driver.find_element(
                        By.XPATH,
                        "//input[contains(@id, 'SYOKEN') or contains(@name, 'SYOKEN')]"
                    )
                except:
                    print(f"  証券コード入力欄が見つかりません")
                    return False

            # 証券コード入力
            search_box.clear()
            search_box.send_keys(security_code)
            time.sleep(1)

            # 検索ボタンをクリック
            search_buttons = [
                "input[value='検索']",
                "button[name*='SEARCH']",
                "#SEARCHBUTTON",
                "input[type='submit']"
            ]

            for selector in search_buttons:
                try:
                    btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if btn.is_displayed():
                        btn.click()
                        break
                except:
                    continue

            time.sleep(5)

            # 検索結果を確認
            return self.download_csv_from_results(security_code)

        except Exception as e:
            print(f"  検索エラー: {e}")
            return False

    def download_csv_from_results(self, security_code):
        """検索結果からCSVをダウンロード"""
        try:
            # 有価証券報告書のリンクを探す
            # 「有価証券報告書」というテキストを含む行を探す
            rows = self.driver.find_elements(By.CSS_SELECTOR, "tr")

            for row in rows:
                row_text = row.text
                if "有価証券報告書" in row_text and "CSV" in row_text:
                    # CSV リンクを探してクリック
                    csv_links = row.find_elements(By.PARTIAL_LINK_TEXT, "CSV")
                    if not csv_links:
                        csv_links = row.find_elements(By.CSS_SELECTOR, "a[href*='CSV']")

                    if csv_links:
                        # 最新のものをダウンロード
                        csv_links[0].click()
                        time.sleep(5)  # ダウンロード待機

                        # ダウンロードされたファイルを移動
                        self.move_downloaded_file(security_code)
                        return True

            print(f"  {security_code}: CSV not found")
            return False

        except Exception as e:
            print(f"  ダウンロードエラー: {e}")
            return False

    def move_downloaded_file(self, security_code):
        """ダウンロードされたファイルを正しい場所に移動"""
        try:
            # tempディレクトリの最新ファイルを取得
            temp_files = list(Path(TEMP_DOWNLOAD_DIR).glob("*.zip"))
            if not temp_files:
                return False

            latest_file = max(temp_files, key=os.path.getctime)

            # ファイル名を生成
            year = datetime.now().year
            new_filename = f"{security_code}_有価証券報告書_{year}.zip"
            new_path = Path(DOWNLOAD_DIR) / new_filename

            # ファイルを移動
            shutil.move(str(latest_file), str(new_path))
            print(f"  Downloaded: {new_filename}")
            return True

        except Exception as e:
            print(f"  ファイル移動エラー: {e}")
            return False

    def run(self):
        """メイン処理"""
        print("="*60)
        print("EDINET RPA Selenium Scraper")
        print("="*60)

        # 証券コード読み込み
        codes = self.load_security_codes()
        print(f"Loaded {len(codes)} security codes\n")

        success = 0
        failed = []

        # 各証券コードを処理
        for idx, code in enumerate(codes, 1):
            print(f"[{idx}/{len(codes)}] Processing {code}")

            # 既存ファイルチェック
            existing_files = list(Path(DOWNLOAD_DIR).glob(f"{code}_*.zip"))
            if existing_files:
                print(f"  Already exists: {existing_files[0].name}")
                success += 1
                continue

            # 検索とダウンロード
            if self.search_edinet(code):
                success += 1
            else:
                failed.append(code)

            # API負荷軽減のため待機
            time.sleep(2)

            # 定期的に進捗を表示
            if idx % 10 == 0:
                print(f"\n進捗: {idx}/{len(codes)} - Success: {success}, Failed: {len(failed)}\n")

        # 結果表示
        print("\n" + "="*60)
        print("DOWNLOAD SUMMARY")
        print(f"Total: {len(codes)}")
        print(f"Success: {success}")
        print(f"Failed: {len(failed)}")

        if failed:
            print(f"\nFailed codes:")
            for code in failed[:20]:
                print(f"  {code}")
            if len(failed) > 20:
                print(f"  ... and {len(failed)-20} more")

        print(f"\nDownload directory: {DOWNLOAD_DIR}")

    def cleanup(self):
        """クリーンアップ"""
        if self.driver:
            self.driver.quit()

def main():
    """メイン関数"""
    scraper = None
    try:
        # Seleniumドライバーのインストール確認
        print("Checking Selenium setup...")

        # WebDriverのインストール（必要に応じて）
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service
            print("Using webdriver-manager for automatic driver setup")
        except ImportError:
            print("Installing webdriver-manager...")
            os.system("pip install webdriver-manager")
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service

        # スクレーパー実行
        scraper = EDINETScraper()
        scraper.run()

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if scraper:
            scraper.cleanup()

if __name__ == "__main__":
    main()