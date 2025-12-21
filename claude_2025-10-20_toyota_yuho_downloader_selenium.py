#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Toyota Motor (7203) EDINET 有価証券報告書ダウンローダー
Based on proven working yuho downloader v004 using Selenium
Downloads 10 years of annual reports (有価証券報告書)
"""

import os
import time
import logging
import sys
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import datetime
import zipfile
from pathlib import Path
import tempfile
import shutil
import uuid

# ログ設定
logger = logging.getLogger('TOYOTA_YUHO_DOWNLOADER')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# Toyota設定
TOYOTA_CODE = "7203"
TOYOTA_NAME = "toyota-motor"
YEARS_TO_DOWNLOAD = 10

# ダウンロードディレクトリ
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\toyota_yuho"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# タイムアウト設定
DOWNLOAD_TIMEOUT = 60  # ダウンロード待機時間

def setup_driver():
    """Chrome WebDriverをセットアップ"""
    logger.info("Chrome WebDriverをセットアップ中...")

    # ユニークなユーザーデータディレクトリを作成
    unique_id = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
    temp_user_data_dir = tempfile.mkdtemp(prefix=f'edinet_toyota_{unique_id}_')

    options = Options()
    options.add_argument(f'--user-data-dir={temp_user_data_dir}')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # ダウンロード設定
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "profile.default_content_settings.popups": 0,
        "intl.accept_languages": "ja,ja_JP"
    }
    options.add_experimental_option("prefs", prefs)

    try:
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        logger.info("Chrome WebDriverセットアップ完了")
        return driver, temp_user_data_dir
    except Exception as e:
        if temp_user_data_dir and os.path.exists(temp_user_data_dir):
            try:
                shutil.rmtree(temp_user_data_dir)
            except:
                pass
        raise e

def wait_for_downloads_to_complete():
    """ダウンロードが完了するのを待つ"""
    logger.info("ダウンロード完了を待機中...")

    max_wait = DOWNLOAD_TIMEOUT
    for i in range(max_wait):
        downloading_files = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith('.crdownload')]

        if not downloading_files:
            time.sleep(2)  # 完全にダウンロード完了を確認
            return True

        time.sleep(1)

        if i % 10 == 0:
            logger.info(f"ダウンロード中... ({i}/{max_wait}秒)")

    return False

def download_toyota_annual_reports():
    """Toyotaの有価証券報告書をダウンロード"""

    driver = None
    temp_user_data_dir = None
    downloaded_files = []

    try:
        # WebDriverセットアップ
        driver, temp_user_data_dir = setup_driver()

        logger.info("="*60)
        logger.info(f"Toyota Motor ({TOYOTA_CODE}) 有価証券報告書ダウンロード開始")
        logger.info(f"対象期間: 過去{YEARS_TO_DOWNLOAD}年")
        logger.info(f"保存先: {DOWNLOAD_DIR}")
        logger.info("="*60)

        # EDINETサイトにアクセス
        logger.info("EDINETサイトにアクセス中...")
        driver.get("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
        time.sleep(3)

        # 証券コード入力欄を探す
        logger.info(f"証券コード {TOYOTA_CODE} を入力中...")

        # 複数の方法で証券コード入力欄を探す
        code_input = None

        # 方法1: IDで検索
        try:
            code_input = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_TextBox_Sec")
        except:
            pass

        # 方法2: 部分IDで検索
        if not code_input:
            try:
                inputs = driver.find_elements(By.XPATH, "//input[contains(@id, 'TextBox_Sec')]")
                if inputs:
                    code_input = inputs[0]
            except:
                pass

        # 方法3: テーブル内で検索
        if not code_input:
            try:
                tables = driver.find_elements(By.TAG_NAME, "table")
                for table in tables:
                    if "証券コード" in table.text:
                        inputs = table.find_elements(By.TAG_NAME, "input")
                        for inp in inputs:
                            if inp.get_attribute("type") == "text":
                                code_input = inp
                                break
                    if code_input:
                        break
            except:
                pass

        if code_input:
            code_input.clear()
            code_input.send_keys(TOYOTA_CODE)
            logger.info(f"証券コード {TOYOTA_CODE} を入力完了")
        else:
            logger.error("証券コード入力欄が見つかりません")
            return []

        # 書類種別で「有価証券報告書」を選択
        logger.info("書類種別を「有価証券報告書」に設定中...")

        # ドロップダウンまたはチェックボックスを探す
        try:
            # 有価証券報告書のチェックボックスを探す
            yuho_checkbox = driver.find_element(By.XPATH, "//input[@type='checkbox' and following-sibling::label[contains(text(), '有価証券報告書')]]")
            if not yuho_checkbox.is_selected():
                yuho_checkbox.click()
            logger.info("有価証券報告書を選択しました")
        except:
            logger.info("有価証券報告書のチェックボックスが見つかりません（デフォルトで選択されている可能性）")

        # 期間を設定（過去10年）
        end_date = datetime.datetime.now()
        start_date = end_date - datetime.timedelta(days=365 * YEARS_TO_DOWNLOAD)

        logger.info(f"検索期間: {start_date.strftime('%Y/%m/%d')} ～ {end_date.strftime('%Y/%m/%d')}")

        # 開始日を設定
        try:
            from_date = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_DatePickerFrom_TextBox")
            from_date.clear()
            from_date.send_keys(start_date.strftime("%Y/%m/%d"))
        except:
            logger.warning("開始日フィールドが見つかりません")

        # 終了日を設定
        try:
            to_date = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_DatePickerTo_TextBox")
            to_date.clear()
            to_date.send_keys(end_date.strftime("%Y/%m/%d"))
        except:
            logger.warning("終了日フィールドが見つかりません")

        # 検索ボタンをクリック
        logger.info("検索実行中...")

        search_button = None
        # 方法1: IDで検索
        try:
            search_button = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_Button_Search")
        except:
            pass

        # 方法2: valueで検索
        if not search_button:
            try:
                search_button = driver.find_element(By.XPATH, "//input[@type='submit' and @value='検索']")
            except:
                pass

        if search_button:
            search_button.click()
            logger.info("検索を実行しました")
            time.sleep(5)  # 検索結果を待つ
        else:
            logger.error("検索ボタンが見つかりません")
            return []

        # 検索結果を処理
        logger.info("検索結果を処理中...")

        # 結果テーブルを探す
        results_table = None
        try:
            results_table = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_GridView1")
        except:
            try:
                results_table = driver.find_element(By.XPATH, "//table[contains(@id, 'GridView')]")
            except:
                logger.error("検索結果テーブルが見つかりません")
                return []

        if results_table:
            rows = results_table.find_elements(By.TAG_NAME, "tr")
            logger.info(f"検索結果: {len(rows)-1}件")  # ヘッダー行を除く

            # 各年の有価証券報告書をダウンロード
            for i, row in enumerate(rows[1:], 1):  # ヘッダー行をスキップ
                try:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if len(cells) >= 5:
                        # 書類種別を確認
                        doc_type = cells[2].text
                        if "有価証券報告書" in doc_type and "訂正" not in doc_type:
                            submit_date = cells[0].text
                            doc_title = cells[1].text

                            logger.info(f"[{i}] ダウンロード: {submit_date} - {doc_title}")

                            # ダウンロードリンクを探す
                            download_links = cells[4].find_elements(By.TAG_NAME, "a")
                            for link in download_links:
                                if "CSV" in link.text or "ダウンロード" in link.text:
                                    # ダウンロード前のファイル数を記録
                                    before_files = set(os.listdir(DOWNLOAD_DIR))

                                    # ダウンロードリンクをクリック
                                    link.click()
                                    time.sleep(2)

                                    # ダウンロード完了を待つ
                                    if wait_for_downloads_to_complete():
                                        # 新しくダウンロードされたファイルを特定
                                        after_files = set(os.listdir(DOWNLOAD_DIR))
                                        new_files = after_files - before_files

                                        if new_files:
                                            new_file = list(new_files)[0]
                                            new_path = os.path.join(DOWNLOAD_DIR, new_file)

                                            # ファイル名を整理
                                            renamed_file = f"{TOYOTA_CODE}_{TOYOTA_NAME}_yuho_{submit_date.replace('/', '-')}.zip"
                                            renamed_path = os.path.join(DOWNLOAD_DIR, renamed_file)

                                            if os.path.exists(renamed_path):
                                                os.remove(renamed_path)
                                            os.rename(new_path, renamed_path)

                                            downloaded_files.append(renamed_path)
                                            logger.info(f"  [OK] 保存: {renamed_file}")

                                    break

                except Exception as e:
                    logger.error(f"行{i}の処理中にエラー: {str(e)}")
                    continue

        logger.info("="*60)
        logger.info(f"ダウンロード完了: {len(downloaded_files)}件")
        for file in downloaded_files:
            logger.info(f"  - {os.path.basename(file)}")

        return downloaded_files

    except Exception as e:
        logger.error(f"エラーが発生しました: {str(e)}")
        import traceback
        traceback.print_exc()
        return []

    finally:
        # クリーンアップ
        if driver:
            driver.quit()

        if temp_user_data_dir and os.path.exists(temp_user_data_dir):
            try:
                shutil.rmtree(temp_user_data_dir)
                logger.info("一時ディレクトリを削除しました")
            except:
                pass

def main():
    """メイン処理"""
    logger.info("Toyota Motor 有価証券報告書ダウンローダー開始")

    # ダウンロード実行
    downloaded_files = download_toyota_annual_reports()

    if downloaded_files:
        logger.info(f"\n[成功] {len(downloaded_files)}件の有価証券報告書をダウンロードしました")
        logger.info(f"保存先: {DOWNLOAD_DIR}")
    else:
        logger.warning("\n有価証券報告書のダウンロードに失敗しました")
        logger.info("手動でのダウンロードを試してください: https://disclosure2.edinet-fsa.go.jp/")

if __name__ == "__main__":
    main()