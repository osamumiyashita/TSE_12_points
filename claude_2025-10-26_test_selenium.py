#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EDINET Selenium Test - 1コードでテスト
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# テスト用証券コード
TEST_CODE = "9506"  # 東北電力

def test_edinet():
    """EDINETページをテスト"""

    # Chrome設定
    chrome_options = Options()
    chrome_options.add_argument('--window-size=1920,1080')

    # WebDriver起動
    print("Starting Chrome...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # EDINETページへ
        print("Navigating to EDINET...")
        driver.get("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
        time.sleep(3)

        # ページのHTMLを確認
        print("Page title:", driver.title)

        # 証券コード入力欄を探す
        print("Looking for search box...")

        # 複数の方法で要素を探す
        search_box = None

        # 方法1: ID vW_SYOKENCODE_MPAGE
        try:
            search_box = driver.find_element(By.ID, "vW_SYOKENCODE_MPAGE")
            print("Found by ID: vW_SYOKENCODE_MPAGE")
        except:
            pass

        # 方法2: name属性で探す
        if not search_box:
            try:
                search_box = driver.find_element(By.NAME, "vW_SYOKENCODE_MPAGE")
                print("Found by NAME")
            except:
                pass

        # 方法3: XPathで探す
        if not search_box:
            try:
                search_box = driver.find_element(By.XPATH, "//input[@type='text'][@maxlength='9999']")
                print("Found by XPATH")
            except:
                pass

        if search_box:
            print(f"Entering code: {TEST_CODE}")
            search_box.clear()
            search_box.send_keys(TEST_CODE)
            time.sleep(2)

            # 検索ボタンを探す
            print("Looking for search button...")

            # 検索ボタンのパターン
            search_btn = None

            try:
                # IDで探す
                search_btn = driver.find_element(By.ID, "SEARCHBUTTON_MPAGE")
                print("Found search button by ID")
            except:
                pass

            if not search_btn:
                try:
                    # valueが「検索」のinput
                    search_btn = driver.find_element(By.XPATH, "//input[@value='検索']")
                    print("Found search button by value")
                except:
                    pass

            if search_btn:
                print("Clicking search button...")
                search_btn.click()
                time.sleep(5)

                # 結果確認
                print("Current URL:", driver.current_url)

                # CSVリンクを探す
                print("Looking for CSV links...")
                csv_links = driver.find_elements(By.PARTIAL_LINK_TEXT, "CSV")
                print(f"Found {len(csv_links)} CSV links")

                # 有価証券報告書を探す
                rows = driver.find_elements(By.TAG_NAME, "tr")
                for row in rows[:10]:  # 最初の10行だけチェック
                    if "有価証券報告書" in row.text:
                        print("Found 有価証券報告書 row:", row.text[:100])
                        break
            else:
                print("Search button not found")
        else:
            print("Search box not found")

            # ページのソースを一部表示
            page_source = driver.page_source
            print("\nPage source sample (first 1000 chars):")
            print(page_source[:1000])

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("\nPress Enter to close browser...")
        input()
        driver.quit()

if __name__ == "__main__":
    test_edinet()