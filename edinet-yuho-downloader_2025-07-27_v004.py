#!/usr/bin/env python3
"""
EDINET 有価証券報告書ダウンローダー v004
年次の有価証券報告書（jpcrp030000-asr-001）のみを確実にダウンロードする

重要な変更点（v003からの改善）:
1. Chrome WebDriverのユーザーデータディレクトリ競合を解決
2. 各セッションで一意のユーザーデータディレクトリを使用
3. より詳細なエラーハンドリング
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

# ログ設定
logger = logging.getLogger('EDINET_v004')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# ダウンロードディレクトリ
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\download"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# タイムアウト設定
DOWNLOAD_TIMEOUT = 45  # ダウンロード待機時間

def setup_driver():
    """既存のChromeセッション（miyashita@j-phoenix.com）に接続"""
    logger.info("既存のChromeセッション（miyashita@j-phoenix.com）に接続します")
    
    options = Options()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    # ダウンロード設定
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "profile.default_content_settings.popups": 0,
        "intl.accept_languages": "ja,ja_JP",
        "profile.default_content_setting_values.notifications": 2,
        "profile.managed_default_content_settings.images": 2,
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False
    }
    options.add_experimental_option("prefs", prefs)
    
    try:
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        logger.info("既存のChromeセッション（miyashita@j-phoenix.com）に接続完了")
        return driver, None  # 既存セッションなのでtempディレクトリなし
    except Exception as e:
        logger.error(f"既存のChromeセッションへの接続に失敗: {str(e)}")
        logger.info("新しいChromeセッションを開始します")
        
        # フォールバック: 新しいセッションを作成
        import uuid
        import time
        unique_id = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
        temp_user_data_dir = tempfile.mkdtemp(prefix=f'edinet_miyashita_{unique_id}_')
        
        options = Options()
        options.add_argument(f'--user-data-dir={temp_user_data_dir}')
        options.add_argument('--remote-debugging-port=9222')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_experimental_option("prefs", prefs)
        
        try:
            driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(10)
            logger.info("新しいChromeセッション開始完了")
            return driver, temp_user_data_dir
        except Exception as e2:
            if temp_user_data_dir and os.path.exists(temp_user_data_dir):
                try:
                    shutil.rmtree(temp_user_data_dir)
                except:
                    pass
            raise e2

def cleanup_temp_dir(temp_dir):
    """一時ディレクトリをクリーンアップ"""
    if temp_dir and os.path.exists(temp_dir):
        try:
            shutil.rmtree(temp_dir)
            logger.info(f"一時ディレクトリを削除: {temp_dir}")
        except Exception as e:
            logger.warning(f"一時ディレクトリの削除に失敗: {temp_dir} - {str(e)}")

def get_directory_files():
    """ディレクトリ内のファイル一覧を取得"""
    try:
        return set([
            f for f in os.listdir(DOWNLOAD_DIR) 
            if os.path.isfile(os.path.join(DOWNLOAD_DIR, f))
        ])
    except Exception as e:
        logger.error(f"ディレクトリ内のファイル一覧取得エラー: {e}")
        return set()

def wait_for_download(original_files, timeout=DOWNLOAD_TIMEOUT):
    """ダウンロード完了を待機"""
    logger.info(f"ダウンロード完了を待機中... (最大{timeout}秒)")
    time.sleep(3)
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        current_files = get_directory_files()
        new_files = current_files - original_files
        
        temp_files = [f for f in new_files if f.endswith('.tmp') or f.endswith('.crdownload')]
        zip_files = [f for f in new_files if f.endswith('.zip')]
        
        if len(zip_files) > 0 and not temp_files:
            logger.info(f"ダウンロード完了: {len(zip_files)}件")
            return zip_files
        
        time.sleep(2)
    
    # タイムアウト後の最終確認
    current_files = get_directory_files()
    new_files = current_files - original_files
    zip_files = [f for f in new_files if f.endswith('.zip')]
    
    if zip_files:
        logger.info(f"タイムアウト後に {len(zip_files)} ZIPファイルを確認")
        return zip_files
    
    return []

def verify_annual_report_content(zip_file_path):
    """
    ダウンロードしたZIPファイルが年次報告書（jpcrp030000-asr-001）を含むか検証
    
    Returns:
        bool: 年次報告書が含まれている場合True
    """
    try:
        with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            
            # jpcrp030000-asr-001で始まるCSVファイルを探す
            annual_report_files = [f for f in file_list if 'jpcrp030000-asr-001' in f and f.endswith('.csv')]
            
            if annual_report_files:
                logger.info(f"★ 年次報告書CSVファイルを確認: {annual_report_files}")
                return True
            else:
                logger.warning(f"× 年次報告書CSVファイルが見つかりません")
                logger.warning(f"含まれているファイル: {file_list}")
                return False
                
    except Exception as e:
        logger.error(f"ZIPファイル検証エラー: {str(e)}")
        return False

def search_and_download_annual_report(driver, ticker, start_date, end_date):
    """
    指定期間で有価証券報告書を検索してダウンロード
    
    Returns:
        tuple: (成功フラグ, ダウンロードファイル名 or None)
    """
    try:
        logger.info(f"検索期間: {start_date} ～ {end_date}")
        
        # EDINETページにアクセス
        driver.get("https://disclosure2.edinet-fsa.go.jp/")
        time.sleep(2)
        
        # 検索条件入力
        search_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "W0018vD_KEYWORD"))
        )
        search_box.clear()
        search_box.send_keys(ticker)
        logger.info(f"証券コード入力: {ticker}")
        
        # すべてのチェックボックスを解除
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
        for checkbox in checkboxes:
            if checkbox.is_selected():
                try:
                    checkbox.click()
                except:
                    pass
        
        # 有価証券報告書のチェックボックスのみ選択
        yuho_checkbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "W0018vCHKSYORUI1"))
        )
        if not yuho_checkbox.is_selected():
            yuho_checkbox.click()
            logger.info("有価証券報告書のみを選択")
        
        # 検索期間を設定
        try:
            start_date_field = driver.find_element(By.ID, "W0018vSTRDATE")
            start_date_field.clear()
            start_date_field.send_keys(start_date)
            
            end_date_field = driver.find_element(By.ID, "W0018vENDDATE")
            end_date_field.clear()
            end_date_field.send_keys(end_date)
            
            logger.info(f"検索期間設定: {start_date} ～ {end_date}")
        except Exception as e:
            logger.warning(f"検索期間設定失敗: {str(e)}")
        
        # 検索実行
        search_button = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "W0018BTNBTN_SEARCH"))
        )
        search_button.click()
        logger.info("検索実行")
        time.sleep(4)
        
        # 検索結果を取得
        document_links = driver.find_elements(By.CSS_SELECTOR, "a[onclick*='TeishutsuShoruiClick']")
        logger.info(f"検索結果: {len(document_links)}件")
        
        # 有価証券報告書を探す（半期・四半期・訂正を除外）
        annual_reports = []
        for idx, doc_link in enumerate(document_links):
            doc_text = doc_link.text.strip()
            logger.info(f"書類 {idx}: '{doc_text}'")
            
            # 年次の有価証券報告書のみを対象とする
            if (doc_text.startswith("有価証券報告書") and 
                "半期" not in doc_text and 
                "四半期" not in doc_text and 
                "訂正" not in doc_text and 
                "臨時" not in doc_text):
                annual_reports.append((doc_link, doc_text))
                logger.info(f"★ 年次有価証券報告書候補: {doc_text}")
        
        if not annual_reports:
            logger.warning("年次有価証券報告書が見つかりませんでした")
            return False, None
        
        # 最初の（通常は最も古い）年次報告書を選択
        target_link, target_text = annual_reports[0]
        logger.info(f"選択された報告書: {target_text}")
        
        # ダウンロード前のファイル一覧を記録
        original_files = get_directory_files()
        
        # 親要素（行）を特定してCSVリンクを探す
        parent = target_link
        for _ in range(5):
            parent = parent.find_element(By.XPATH, "..")
            if parent.tag_name == "tr":
                break
        
        csv_downloaded = False
        
        if parent.tag_name == "tr":
            # 同じ行のCSVリンクを探す
            row_links = parent.find_elements(By.TAG_NAME, "a")
            for link in row_links:
                link_text = link.text.strip()
                onclick = link.get_attribute('onclick') or ""
                
                if "CSV" in link_text or "CsvDownloadClick" in onclick:
                    logger.info(f"CSVリンク発見: {link_text}")
                    try:
                        link.click()
                        logger.info("CSVダウンロード開始")
                        csv_downloaded = True
                        break
                    except Exception as e:
                        logger.warning(f"CSVリンククリック失敗: {str(e)}")
        
        # 同じ行にCSVリンクがない場合は詳細ページに移動
        if not csv_downloaded:
            logger.info("詳細ページに移動してCSVを探します")
            target_link.click()
            time.sleep(3)
            
            # 詳細ページでCSVリンクを探す
            detail_csv_links = driver.find_elements(By.CSS_SELECTOR, "a[onclick*='CsvDownloadClick']")
            if detail_csv_links:
                detail_csv_links[0].click()
                logger.info("詳細ページでCSVダウンロード開始")
                csv_downloaded = True
        
        if not csv_downloaded:
            logger.error("CSVダウンロードリンクが見つかりませんでした")
            return False, None
        
        # ダウンロード完了を待機
        downloaded_files = wait_for_download(original_files)
        
        if downloaded_files:
            downloaded_file = downloaded_files[0]
            full_path = os.path.join(DOWNLOAD_DIR, downloaded_file)
            
            # 年次報告書の内容を検証
            if verify_annual_report_content(full_path):
                logger.info(f"✓ 年次報告書のダウンロードに成功: {downloaded_file}")
                return True, downloaded_file
            else:
                logger.warning(f"× ダウンロードされたファイルは年次報告書ではありません: {downloaded_file}")
                # 無効なファイルを削除
                try:
                    os.remove(full_path)
                    logger.info(f"無効なファイルを削除: {downloaded_file}")
                except:
                    pass
                return False, None
        else:
            logger.error("ファイルのダウンロードに失敗しました")
            return False, None
            
    except Exception as e:
        logger.error(f"検索・ダウンロード中にエラー: {str(e)}")
        return False, None

def download_annual_report(ticker, full_name=None):
    """
    年次有価証券報告書をダウンロード
    複数の検索期間で試行してjpcrp030000-asr-001を含むファイルを確実に取得
    """
    driver = None
    temp_user_data_dir = None
    
    # ファイル名用の識別子
    file_prefix = full_name if full_name else ticker
    
    # 検索期間のリスト（新しい順）
    search_periods = [
        ("2024/01/01", "2024/12/31"),  # 2024年
        ("2023/01/01", "2023/12/31"),  # 2023年
        ("2022/01/01", "2022/12/31"),  # 2022年
        ("2021/01/01", "2021/12/31"),  # 2021年
    ]
    
    try:
        driver, temp_user_data_dir = setup_driver()
        
        # 各検索期間で試行
        for start_date, end_date in search_periods:
            logger.info(f"{'='*60}")
            logger.info(f"検索期間 {start_date} ～ {end_date} で年次報告書を検索")
            logger.info(f"{'='*60}")
            
            success, downloaded_file = search_and_download_annual_report(
                driver, ticker, start_date, end_date
            )
            
            if success and downloaded_file:
                # ファイル名を変更
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                new_filename = f"{file_prefix}_Annual_Report_{timestamp}.zip"
                
                old_path = os.path.join(DOWNLOAD_DIR, downloaded_file)
                new_path = os.path.join(DOWNLOAD_DIR, new_filename)
                
                # 重複ファイル名の処理
                counter = 1
                while os.path.exists(new_path):
                    new_filename = f"{file_prefix}_Annual_Report_{timestamp}_{counter}.zip"
                    new_path = os.path.join(DOWNLOAD_DIR, new_filename)
                    counter += 1
                
                os.rename(old_path, new_path)
                logger.info(f"ファイル名変更: {downloaded_file} → {new_filename}")
                
                return True, [new_filename]
            
            logger.info(f"検索期間 {start_date}～{end_date} では年次報告書が見つかりませんでした")
            time.sleep(2)  # 次の検索前に少し待機
        
        logger.error("すべての検索期間で年次報告書が見つかりませんでした")
        return False, []
        
    except Exception as e:
        logger.error(f"処理中にエラーが発生: {str(e)}")
        return False, []
    finally:
        if driver:
            try:
                driver.quit()
                logger.info("ブラウザを終了")
            except:
                pass
        # 一時ディレクトリをクリーンアップ
        cleanup_temp_dir(temp_user_data_dir)

def main():
    """メイン関数"""
    if len(sys.argv) != 2:
        print("使用方法: python edinet-yuho-downloader_2025-07-27_v004.py <証券コード または 証券コード_会社名>")
        print("例: python edinet-yuho-downloader_2025-07-27_v004.py 4335")
        print("例: python edinet-yuho-downloader_2025-07-27_v004.py 4335_ips-holdings-co")
        sys.exit(1)
    
    full_input = sys.argv[1]
    
    # 証券コード（最初の4桁）を抽出
    ticker_code = full_input[:4] if len(full_input) >= 4 else full_input
    
    # 証券コードの検証
    if not ticker_code.isdigit() or len(ticker_code) != 4:
        print("エラー: 証券コードは4桁の数字で始まる必要があります")
        sys.exit(1)
    
    print(f"入力: '{full_input}'")
    print(f"証券コード '{ticker_code}' で年次有価証券報告書を検索します...")
    print(f"保存先: {DOWNLOAD_DIR}")
    print()
    
    # 年次報告書のダウンロード実行
    success, files = download_annual_report(ticker_code, full_input)
    
    if success:
        print("\n" + "="*60)
        print("年次有価証券報告書のダウンロード成功！")
        print("="*60)
        print(f"ダウンロードしたファイル数: {len(files)}件")
        for file in files:
            print(f"- {file}")
        print(f"保存先: {DOWNLOAD_DIR}")
        print("\n注意: jpcrp030000-asr-001_*.csvファイルが年次報告書データです")
    else:
        print("\n" + "="*60)
        print("年次有価証券報告書のダウンロード失敗")
        print("="*60)
        print("以下の可能性があります:")
        print("1. この会社は年次の有価証券報告書を提出していない")
        print("2. 報告書が四半期・半期報告書のみ")
        print("3. ネットワークエラーまたは一時的な問題")

if __name__ == "__main__":
    main()