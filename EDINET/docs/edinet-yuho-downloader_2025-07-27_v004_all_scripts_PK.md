# EDINET 年次報告書ダウンロード・処理ツール v004

このドキュメントには、EDINET 年次報告書の処理に必要な4つのスクリプトのv004バージョンが含まれています。

主な改善点:
- Chrome WebDriverのユーザーデータディレクトリの競合を解決
- 各セッションで一意のユーザーデータディレクトリを使用
- エラーハンドリングの改善

## 1. edinet-yuho-downloader_2025-07-27_v004.py

```python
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
    """ChromeDriverの設定と起動（一意のユーザーデータディレクトリを使用）"""
    # 一時的なユーザーデータディレクトリを作成
    temp_user_data_dir = tempfile.mkdtemp(prefix='edinet_chrome_')
    logger.info(f"一時ユーザーデータディレクトリ: {temp_user_data_dir}")
    
    options = Options()
    options.add_argument(f'--user-data-dir={temp_user_data_dir}')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-notifications')
    options.add_argument('--disable-logging')
    options.add_argument('--log-level=3')
    options.add_argument('--silent')
    options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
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
        logger.info("Chrome準備完了")
        return driver, temp_user_data_dir
    except Exception as e:
        # 一時ディレクトリをクリーンアップ
        if os.path.exists(temp_user_data_dir):
            try:
                shutil.rmtree(temp_user_data_dir)
            except:
                pass
        raise e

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
```

## 2. edinet-yuho-downloader_2025-07-27_v004_unzip.py

```python
#!/usr/bin/env python3
"""
EDINET ZIPファイル解凍ツール v004
年次報告書ZIPファイルを解凍してjpcrp030000-asr-001ファイルの存在を確認
"""

import os
import sys
import zipfile
import logging
from pathlib import Path

# ログ設定
logger = logging.getLogger('EDINET_UNZIP_v004')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

def find_annual_report_files(extract_dir):
    """
    解凍されたディレクトリから年次報告書ファイルを探す
    
    Returns:
        dict: ファイルタイプ別のファイルリスト
    """
    annual_files = {
        'main_report': [],      # jpcrp030000-asr-001 (メイン年次報告書)
        'audit_report': [],     # jpaud-aai-cc-001, jpaud-aar-cn-001 (監査報告書)
        'other_files': []       # その他のファイル
    }
    
    extract_path = Path(extract_dir)
    
    # すべてのCSVファイルを検索
    csv_files = list(extract_path.rglob('*.csv'))
    
    for csv_file in csv_files:
        filename = csv_file.name
        
        if 'jpcrp030000-asr-001' in filename:
            annual_files['main_report'].append(csv_file)
            logger.info(f"★ メイン年次報告書: {csv_file.relative_to(extract_path)}")
        elif 'jpaud-aai-cc-001' in filename or 'jpaud-aar-cn-001' in filename:
            annual_files['audit_report'].append(csv_file)
            logger.info(f"★ 監査報告書: {csv_file.relative_to(extract_path)}")
        else:
            annual_files['other_files'].append(csv_file)
            logger.info(f"• その他のファイル: {csv_file.relative_to(extract_path)}")
    
    return annual_files

def unzip_annual_report(zip_file_path):
    """
    年次報告書ZIPファイルを解凍し、内容を検証する
    
    Args:
        zip_file_path: ZIPファイルのパス
    
    Returns:
        tuple: (成功フラグ, 解凍先ディレクトリパス, 年次報告書ファイル情報)
    """
    try:
        zip_path = Path(zip_file_path)
        
        # ZIPファイルの存在確認
        if not zip_path.exists():
            error_msg = f"エラー: ZIPファイルが見つかりません: {zip_file_path}"
            logger.error(error_msg)
            return False, None, None
        
        if not zip_path.suffix.lower() == '.zip':
            error_msg = f"エラー: 指定されたファイルはZIPファイルではありません: {zip_file_path}"
            logger.error(error_msg)
            return False, None, None
        
        # 解凍先ディレクトリを作成
        extract_dir_name = zip_path.stem
        extract_dir_path = zip_path.parent / extract_dir_name
        
        if extract_dir_path.exists():
            logger.warning(f"警告: 解凍先ディレクトリが既に存在します: {extract_dir_path}")
            # 番号を付けて新しいディレクトリを作成
            counter = 1
            while extract_dir_path.exists():
                extract_dir_path = zip_path.parent / f"{extract_dir_name}_{counter}"
                counter += 1
            logger.info(f"新しいディレクトリ名: {extract_dir_path}")
        
        extract_dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"解凍先ディレクトリを作成: {extract_dir_path}")
        
        # ZIPファイルを解凍
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            logger.info(f"ZIPファイル内のファイル数: {len(file_list)}")
            
            # ファイル一覧を表示
            for file_info in zip_ref.filelist:
                size_kb = file_info.file_size / 1024
                logger.info(f"  - {file_info.filename} ({size_kb:.1f} KB)")
            
            # 解凍実行
            zip_ref.extractall(extract_dir_path)
            logger.info(f"解凍完了: {len(file_list)}個のファイルを解凍")
        
        # 年次報告書ファイルを検索・分析
        annual_files = find_annual_report_files(extract_dir_path)
        
        # 結果サマリー
        logger.info("="*50)
        logger.info("年次報告書ファイル検索結果:")
        logger.info("="*50)
        
        if annual_files['main_report']:
            logger.info(f"✓ メイン年次報告書: {len(annual_files['main_report'])}件")
            for file in annual_files['main_report']:
                size_mb = file.stat().st_size / (1024 * 1024)
                logger.info(f"  - {file.name} ({size_mb:.2f} MB)")
        else:
            logger.warning("× メイン年次報告書 (jpcrp030000-asr-001) が見つかりません")
        
        if annual_files['audit_report']:
            logger.info(f"✓ 監査報告書: {len(annual_files['audit_report'])}件")
            for file in annual_files['audit_report']:
                size_kb = file.stat().st_size / 1024
                logger.info(f"  - {file.name} ({size_kb:.1f} KB)")
        
        if annual_files['other_files']:
            logger.info(f"• その他のファイル: {len(annual_files['other_files'])}件")
        
        # 成功判定
        success = len(annual_files['main_report']) > 0
        
        if success:
            logger.info("✓ 年次報告書の解凍が成功しました")
        else:
            logger.warning("× 年次報告書ファイルが含まれていません")
        
        return success, str(extract_dir_path), annual_files
        
    except zipfile.BadZipFile:
        error_msg = f"エラー: 破損したZIPファイルです: {zip_file_path}"
        logger.error(error_msg)
        return False, None, None
    except PermissionError:
        error_msg = f"エラー: ファイルへのアクセス権限がありません: {zip_file_path}"
        logger.error(error_msg)
        return False, None, None
    except Exception as e:
        error_msg = f"予期しないエラーが発生しました: {str(e)}"
        logger.error(error_msg)
        return False, None, None

def main():
    """メイン関数"""
    if len(sys.argv) != 2:
        print("使用方法: python edinet-yuho-downloader_2025-07-27_v004_unzip.py <ZIPファイルパス>")
        print("例: python edinet-yuho-downloader_2025-07-27_v004_unzip.py \"G:\\path\\to\\4335_ips-holdings-co_Annual_Report_20250727_123456.zip\"")
        print()
        print("このツールは年次報告書ZIPファイルを解凍し、jpcrp030000-asr-001ファイルの存在を確認します。")
        sys.exit(1)
    
    zip_file_path = sys.argv[1]
    print(f"\n年次報告書ZIPファイルを解凍します: {zip_file_path}")
    print("-" * 80)
    
    # 解凍実行
    success, extract_dir, annual_files = unzip_annual_report(zip_file_path)
    
    print("-" * 80)
    if success:
        print(f"\n年次報告書の解凍成功！")
        print(f"解凍先: {extract_dir}")
        
        if annual_files and annual_files['main_report']:
            print(f"\n年次報告書メインファイル:")
            for file in annual_files['main_report']:
                print(f"  - {file}")
        
    else:
        print(f"\n解凍失敗または年次報告書ファイルなし")
        if extract_dir:
            print(f"解凍先: {extract_dir}")
        print("\nこのZIPファイルには年次報告書 (jpcrp030000-asr-001) が含まれていません。")
        print("四半期・半期報告書である可能性があります。")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## 3. edinet-yuho-downloader_2025-07-27_v004_extract.py

```python
#!/usr/bin/env python3
"""
EDINET 年次報告書抽出ツール v004
年次報告書メインファイル（jpcrp030000-asr-001）をallディレクトリに抽出
"""

import os
import sys
import shutil
import logging
from pathlib import Path
import re

# ログ設定
logger = logging.getLogger('EDINET_EXTRACT_v004')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# 出力ディレクトリ
DEFAULT_OUTPUT_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\download\all"

def extract_company_identifier(file_path):
    """
    ファイルパスから会社識別子を抽出する
    
    Examples:
        - .../4335_ips-holdings-co_Annual_Report_20250727_123456/... → "4335_ips-holdings-co"
        - .../4335_Annual_Report_20250727_123456/... → "4335"
    
    Returns:
        str: 会社識別子
    """
    path_parts = Path(file_path).parts
    
    # パターン1: 会社名付き年次報告書
    pattern1 = re.compile(r'^(\d{4}_[^_]+)_Annual_Report_\d{8}_\d{6}')
    
    # パターン2: 証券コードのみ年次報告書
    pattern2 = re.compile(r'^(\d{4})_Annual_Report_\d{8}_\d{6}')
    
    for part in path_parts:
        match = pattern1.match(part)
        if match:
            return match.group(1)
        
        match = pattern2.match(part)
        if match:
            return match.group(1)
    
    # ファイル名から証券コードを抽出（フォールバック）
    filename = Path(file_path).name
    if filename.startswith('jpcrp030000-asr-001_'):
        # jpcrp030000-asr-001_E00036-000_2025-03-31_01_2025-06-26.csv
        # E番号から会社を特定するのは困難なので、親ディレクトリ名から推測
        for part in reversed(path_parts):
            if re.match(r'^\d{4}', part):
                return part[:4]
    
    return ""

def check_file_already_extracted(annual_report_file, output_dir):
    """
    年次報告書ファイルが既にallディレクトリに抽出されているかチェック
    
    Returns:
        tuple: (既存フラグ, 既存ファイルパス or None)
    """
    try:
        output_path = Path(output_dir)
        if not output_path.exists():
            return False, None
        
        # 会社識別子を抽出
        company_id = extract_company_identifier(annual_report_file)
        source_filename = Path(annual_report_file).name
        
        if company_id:
            expected_filename = f"{company_id}_{source_filename}"
        else:
            expected_filename = source_filename
        
        expected_path = output_path / expected_filename
        
        if expected_path.exists():
            logger.info(f"既存ファイル発見: {expected_path}")
            return True, str(expected_path)
        
        return False, None
        
    except Exception as e:
        logger.warning(f"既存ファイルチェック中にエラー: {str(e)}")
        return False, None

def extract_annual_report_file(annual_report_file, output_dir=None, force_overwrite=False):
    """
    年次報告書メインファイルをallディレクトリに抽出
    
    Args:
        annual_report_file: 年次報告書CSVファイルのパス
        output_dir: 出力ディレクトリ（省略時はデフォルト）
        force_overwrite: 既存ファイルを強制上書きするかどうか
    
    Returns:
        tuple: (成功フラグ, 新しいファイルパス or エラーメッセージ)
    """
    try:
        source_path = Path(annual_report_file)
        
        # ファイルの存在確認
        if not source_path.exists():
            error_msg = f"エラー: ファイルが見つかりません: {annual_report_file}"
            logger.error(error_msg)
            return False, error_msg
        
        if not source_path.suffix.lower() == '.csv':
            error_msg = f"エラー: CSVファイルではありません: {annual_report_file}"
            logger.error(error_msg)
            return False, error_msg
        
        # 年次報告書ファイルかどうか確認
        if 'jpcrp030000-asr-001' not in source_path.name:
            error_msg = f"エラー: 年次報告書ファイル (jpcrp030000-asr-001) ではありません: {source_path.name}"
            logger.error(error_msg)
            return False, error_msg
        
        # 出力ディレクトリの設定
        if output_dir is None:
            output_dir = DEFAULT_OUTPUT_DIR
        output_path = Path(output_dir)
        
        # 既存ファイルの確認
        if not force_overwrite:
            exists, existing_path = check_file_already_extracted(annual_report_file, output_dir)
            if exists:
                skip_msg = f"スキップ: ファイルが既に存在します: {existing_path}"
                logger.info(skip_msg)
                return True, f"SKIPPED: {existing_path}"
        
        # 出力ディレクトリを作成
        output_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"出力ディレクトリ: {output_path}")
        
        # 会社識別子を抽出
        company_id = extract_company_identifier(annual_report_file)
        
        if company_id:
            new_filename = f"{company_id}_{source_path.name}"
            logger.info(f"会社識別子を検出: {company_id}")
        else:
            new_filename = source_path.name
            logger.warning("会社識別子が見つかりませんでした。元のファイル名を使用します。")
        
        # 新しいファイルパス
        new_file_path = output_path / new_filename
        
        # 重複ファイル名の処理
        if new_file_path.exists() and not force_overwrite:
            logger.warning(f"警告: ファイルが既に存在します: {new_file_path}")
            base_name = new_file_path.stem
            extension = new_file_path.suffix
            counter = 1
            while new_file_path.exists():
                new_filename = f"{base_name}_{counter}{extension}"
                new_file_path = output_path / new_filename
                counter += 1
            logger.info(f"新しいファイル名: {new_filename}")
        
        # ファイルをコピー
        shutil.copy2(source_path, new_file_path)
        logger.info(f"年次報告書ファイルをコピー: {source_path.name} → {new_filename}")
        
        # ファイルサイズ確認
        original_size = source_path.stat().st_size
        copied_size = new_file_path.stat().st_size
        
        if original_size == copied_size:
            size_mb = copied_size / (1024 * 1024)
            logger.info(f"ファイルサイズ確認: {size_mb:.2f} MB (正常)")
        else:
            logger.warning(f"ファイルサイズが一致しません: 元={original_size:,} bytes, コピー={copied_size:,} bytes")
        
        return True, str(new_file_path)
        
    except PermissionError:
        error_msg = f"エラー: ファイルへのアクセス権限がありません: {annual_report_file}"
        logger.error(error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"予期しないエラーが発生しました: {str(e)}"
        logger.error(error_msg)
        return False, error_msg

def find_annual_report_in_directory(directory_path):
    """
    指定されたディレクトリから年次報告書ファイル（jpcrp030000-asr-001）を探す
    
    Returns:
        list: 年次報告書ファイルのパスリスト
    """
    dir_path = Path(directory_path)
    annual_files = []
    
    if dir_path.exists():
        csv_files = list(dir_path.rglob('jpcrp030000-asr-001_*.csv'))
        annual_files.extend(csv_files)
    
    return annual_files

def main():
    """メイン関数"""
    if len(sys.argv) < 2:
        print("使用方法: python edinet-yuho-downloader_2025-07-27_v004_extract.py <年次報告書CSVファイルまたはディレクトリ> [出力ディレクトリ] [--force]")
        print()
        print("例1: CSVファイルを直接指定")
        print("  python edinet-yuho-downloader_2025-07-27_v004_extract.py \"G:\\path\\to\\jpcrp030000-asr-001_E00036-000_2025-03-31_01_2025-06-26.csv\"")
        print()
        print("例2: 解凍されたディレクトリを指定（自動的に年次報告書ファイルを検索）")
        print("  python edinet-yuho-downloader_2025-07-27_v004_extract.py \"G:\\path\\to\\4335_ips-holdings-co_Annual_Report_20250727_123456\"")
        print()
        print("例3: 既存ファイルを強制上書き")
        print("  python edinet-yuho-downloader_2025-07-27_v004_extract.py \"path/to/file.csv\" --force")
        print()
        print(f"デフォルト出力ディレクトリ: {DEFAULT_OUTPUT_DIR}")
        sys.exit(1)
    
    input_path = sys.argv[1]
    
    # オプション解析
    force_overwrite = False
    output_dir = None
    
    for arg in sys.argv[2:]:
        if arg == "--force":
            force_overwrite = True
        elif not arg.startswith("--"):
            output_dir = arg
    
    print(f"\n年次報告書ファイルを抽出します: {input_path}")
    if output_dir:
        print(f"出力ディレクトリ: {output_dir}")
    if force_overwrite:
        print("モード: 既存ファイル強制上書き")
    else:
        print("モード: 既存ファイルスキップ")
    
    print("-" * 80)
    
    # 入力がファイルかディレクトリか判定
    input_path_obj = Path(input_path)
    
    if input_path_obj.is_file():
        # ファイルが直接指定された場合
        annual_files = [input_path]
    elif input_path_obj.is_dir():
        # ディレクトリが指定された場合、年次報告書ファイルを検索
        logger.info(f"ディレクトリから年次報告書ファイルを検索: {input_path}")
        annual_files = find_annual_report_in_directory(input_path)
        
        if not annual_files:
            print(f"\n✗ 年次報告書ファイルが見つかりません")
            print(f"ディレクトリ: {input_path}")
            print("jpcrp030000-asr-001_*.csvファイルが存在しません。")
            sys.exit(1)
        
        logger.info(f"年次報告書ファイルを発見: {len(annual_files)}件")
        for file in annual_files:
            logger.info(f"  - {file}")
    else:
        print(f"\n✗ 指定されたパスが見つかりません: {input_path}")
        sys.exit(1)
    
    # 各年次報告書ファイルを抽出
    success_count = 0
    for annual_file in annual_files:
        logger.info(f"\n年次報告書ファイルを処理: {Path(annual_file).name}")
        
        success, result = extract_annual_report_file(annual_file, output_dir, force_overwrite)
        
        if success:
            if result.startswith("SKIPPED:"):
                logger.info(f"スキップ: {result[9:]}")
            else:
                logger.info(f"抽出成功: {result}")
                success_count += 1
        else:
            logger.error(f"抽出失敗: {result}")
    
    print("-" * 80)
    if success_count > 0:
        print(f"\n年次報告書ファイルの抽出成功！")
        print(f"処理済みファイル数: {success_count}件")
        print(f"出力ディレクトリ: {output_dir or DEFAULT_OUTPUT_DIR}")
    else:
        print(f"\n年次報告書ファイルの抽出失敗")
        print("エラーの詳細は上記のログを確認してください。")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## 4. edinet-yuho-downloader_2025-07-27_v004_batch.py

```python
#!/usr/bin/env python3
"""
EDINET 年次報告書バッチ処理ツール v004
複数の会社の年次報告書を一括で処理（ダウンロード → 解凍 → 抽出）

重要な改善点:
- Chrome WebDriverのユーザーデータディレクトリ競合を解決
- 各ステップでの検証機能
- 失敗した会社の詳細なログ出力
"""

import os
import sys
import subprocess
import logging
import time
from pathlib import Path
import glob

# ログ設定
logger = logging.getLogger('EDINET_BATCH_v004')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# スクリプトのパス
BASE_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
DOWNLOAD_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v004.py")
UNZIP_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v004_unzip.py")
EXTRACT_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v004_extract.py")

# 作業ディレクトリ
WORK_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\download"

# 処理対象企業リスト
COMPANIES = [
    "1929_nittoc-construct"
]

def run_command(command, description, timeout=600):
    """
    コマンドを実行し、結果を返す
    
    Args:
        command: 実行するコマンド（リスト形式）
        description: コマンドの説明
        timeout: タイムアウト時間（秒）
    
    Returns:
        tuple: (成功フラグ, 出力, エラー出力)
    """
    try:
        logger.info(f"実行中: {description}")
        logger.info(f"コマンド: {' '.join(command)}")
        
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            cwd=BASE_DIR,
            timeout=timeout
        )
        
        if result.returncode == 0:
            logger.info(f"成功: {description}")
            return True, result.stdout, result.stderr
        else:
            logger.error(f"失敗: {description}")
            logger.error(f"エラーコード: {result.returncode}")
            if result.stderr:
                logger.error(f"エラー出力: {result.stderr}")
            if result.stdout:
                logger.error(f"標準出力: {result.stdout}")
            return False, result.stdout, result.stderr
            
    except subprocess.TimeoutExpired:
        logger.error(f"タイムアウト: {description} ({timeout}秒経過)")
        return False, "", f"タイムアウトが発生しました ({timeout}秒)"
    except Exception as e:
        logger.error(f"例外発生: {description} - {str(e)}")
        return False, "", str(e)

def find_downloaded_annual_report(company_code):
    """
    ダウンロードされた年次報告書ZIPファイルを検索
    
    Returns:
        str or None: 年次報告書ZIPファイルのパス
    """
    # パターン: {company_code}_Annual_Report_*.zip
    pattern = os.path.join(WORK_DIR, f"{company_code}_Annual_Report_*.zip")
    zip_files = glob.glob(pattern)
    
    if zip_files:
        # 最新のファイルを返す
        latest_zip = max(zip_files, key=os.path.getctime)
        logger.info(f"年次報告書ZIPファイルを発見: {latest_zip}")
        return latest_zip
    else:
        logger.warning(f"年次報告書ZIPファイルが見つかりません: {pattern}")
        return None

def find_extracted_annual_report_dir(company_code):
    """
    解凍された年次報告書ディレクトリを検索
    
    Returns:
        str or None: 解凍されたディレクトリのパス
    """
    # パターン: {company_code}_Annual_Report_*
    pattern = os.path.join(WORK_DIR, f"{company_code}_Annual_Report_*")
    directories = glob.glob(pattern)
    
    # ZIPファイルを除外してディレクトリのみを抽出
    extracted_dirs = [d for d in directories if os.path.isdir(d)]
    
    if extracted_dirs:
        # 最新のディレクトリを返す
        latest_dir = max(extracted_dirs, key=os.path.getctime)
        logger.info(f"解凍済みディレクトリを発見: {latest_dir}")
        return latest_dir
    else:
        logger.warning(f"解凍済みディレクトリが見つかりません: {pattern}")
        return None

def find_annual_report_csv(company_code):
    """
    年次報告書メインCSVファイル（jpcrp030000-asr-001）を検索
    
    Returns:
        str or None: 年次報告書CSVファイルのパス
    """
    # 解凍されたディレクトリを探す
    extracted_dir = find_extracted_annual_report_dir(company_code)
    
    if not extracted_dir:
        return None
    
    # jpcrp030000-asr-001で始まるCSVファイルを探す
    csv_pattern = os.path.join(extracted_dir, "**", "jpcrp030000-asr-001_*.csv")
    csv_files = glob.glob(csv_pattern, recursive=True)
    
    if csv_files:
        # 最新のファイルを返す
        latest_csv = max(csv_files, key=os.path.getctime)
        logger.info(f"年次報告書CSVファイルを発見: {latest_csv}")
        return latest_csv
    else:
        logger.warning(f"年次報告書CSVファイルが見つかりません: {csv_pattern}")
        return None

def process_company(company_code):
    """
    1つの会社について年次報告書の完全な処理を実行
    
    Args:
        company_code: 会社コード（例: "4335_ips-holdings-co"）
    
    Returns:
        dict: 処理結果の詳細情報
    """
    result = {
        'company': company_code,
        'download_success': False,
        'unzip_success': False,
        'extract_success': False,
        'annual_report_found': False,
        'error_messages': []
    }
    
    logger.info(f"{'='*70}")
    logger.info(f"年次報告書処理開始: {company_code}")
    logger.info(f"{'='*70}")
    
    try:
        # ステップ1: 年次報告書ダウンロード
        logger.info(f"ステップ1: {company_code} の年次報告書をダウンロード")
        download_cmd = ["python", DOWNLOAD_SCRIPT, company_code]
        success, stdout, stderr = run_command(download_cmd, f"年次報告書ダウンロード - {company_code}", timeout=300)
        
        if not success:
            error_msg = f"年次報告書のダウンロードに失敗: {company_code}"
            logger.error(error_msg)
            result['error_messages'].append(error_msg)
            return result
        
        result['download_success'] = True
        time.sleep(3)  # ファイルシステムの安定化待ち
        
        # ステップ2: ZIPファイル解凍
        logger.info(f"ステップ2: {company_code} の年次報告書ZIPファイルを解凍")
        zip_file = find_downloaded_annual_report(company_code)
        
        if not zip_file:
            error_msg = f"ダウンロードされた年次報告書ZIPファイルが見つかりません: {company_code}"
            logger.error(error_msg)
            result['error_messages'].append(error_msg)
            return result
        
        unzip_cmd = ["python", UNZIP_SCRIPT, zip_file]
        success, stdout, stderr = run_command(unzip_cmd, f"年次報告書解凍 - {company_code}")
        
        if not success:
            error_msg = f"年次報告書ZIPファイルの解凍に失敗: {company_code}"
            logger.error(error_msg)
            result['error_messages'].append(error_msg)
            return result
        
        result['unzip_success'] = True
        time.sleep(2)
        
        # ステップ3: 年次報告書CSVファイル検索・確認
        logger.info(f"ステップ3: {company_code} の年次報告書CSVファイルを検索")
        annual_csv = find_annual_report_csv(company_code)
        
        if not annual_csv:
            error_msg = f"年次報告書CSVファイル (jpcrp030000-asr-001) が見つかりません: {company_code}"
            logger.error(error_msg)
            result['error_messages'].append(error_msg)
            return result
        
        result['annual_report_found'] = True
        logger.info(f"OK 年次報告書CSVファイル確認: {Path(annual_csv).name}")
        
        # ステップ4: 年次報告書抽出
        logger.info(f"ステップ4: {company_code} の年次報告書をallディレクトリに抽出")
        extract_cmd = ["python", EXTRACT_SCRIPT, annual_csv]
        success, stdout, stderr = run_command(extract_cmd, f"年次報告書抽出 - {company_code}")
        
        if not success:
            error_msg = f"年次報告書の抽出に失敗: {company_code}"
            logger.error(error_msg)
            result['error_messages'].append(error_msg)
            return result
        
        result['extract_success'] = True
        logger.info(f"SUCCESS 年次報告書処理完了: {company_code}")
        
        return result
        
    except Exception as e:
        error_msg = f"予期しないエラーが発生: {company_code} - {str(e)}"
        logger.error(error_msg)
        result['error_messages'].append(error_msg)
        return result

def main():
    """メイン関数"""
    logger.info("EDINET 年次報告書バッチ処理 v004 を開始します")
    logger.info(f"処理対象: {', '.join(COMPANIES)}")
    logger.info(f"作業ディレクトリ: {WORK_DIR}")
    
    # スクリプトファイルの存在確認
    scripts = [DOWNLOAD_SCRIPT, UNZIP_SCRIPT, EXTRACT_SCRIPT]
    for script in scripts:
        if not os.path.exists(script):
            logger.error(f"スクリプトファイルが見つかりません: {script}")
            sys.exit(1)
    
    # 作業ディレクトリの存在確認
    if not os.path.exists(WORK_DIR):
        logger.error(f"作業ディレクトリが見つかりません: {WORK_DIR}")
        sys.exit(1)
    
    results = []
    
    # 各会社を処理
    for company_code in COMPANIES:
        try:
            result = process_company(company_code)
            results.append(result)
            
            # 次の会社の処理前に待機
            if company_code != COMPANIES[-1]:  # 最後の会社でなければ
                logger.info("次の会社の処理まで10秒待機...")
                time.sleep(10)
                
        except Exception as e:
            logger.error(f"処理中に予期しないエラーが発生: {company_code} - {str(e)}")
            error_result = {
                'company': company_code,
                'download_success': False,
                'unzip_success': False,
                'extract_success': False,
                'annual_report_found': False,
                'error_messages': [f"予期しないエラー: {str(e)}"]
            }
            results.append(error_result)
    
    # 結果サマリー
    logger.info(f"{'='*70}")
    logger.info("年次報告書バッチ処理完了")
    logger.info(f"{'='*70}")
    
    successful_companies = []
    failed_companies = []
    
    for result in results:
        if result['extract_success'] and result['annual_report_found']:
            successful_companies.append(result['company'])
        else:
            failed_companies.append(result)
    
    logger.info(f"成功: {len(successful_companies)}件")
    for company in successful_companies:
        logger.info(f"  SUCCESS {company} - 年次報告書処理完了")
    
    if failed_companies:
        logger.info(f"失敗: {len(failed_companies)}件")
        for result in failed_companies:
            company = result['company']
            logger.info(f"  FAILED {company}")
            
            # 詳細なエラー情報
            if result['download_success']:
                logger.info(f"    - ダウンロード: OK")
            else:
                logger.info(f"    - ダウンロード: FAIL")
            
            if result['unzip_success']:
                logger.info(f"    - 解凍: OK")
            else:
                logger.info(f"    - 解凍: FAIL")
            
            if result['annual_report_found']:
                logger.info(f"    - 年次報告書発見: OK")
            else:
                logger.info(f"    - 年次報告書発見: FAIL (jpcrp030000-asr-001なし)")
            
            if result['extract_success']:
                logger.info(f"    - 抽出: OK")
            else:
                logger.info(f"    - 抽出: FAIL")
            
            for error_msg in result['error_messages']:
                logger.info(f"    - エラー: {error_msg}")
    
    logger.info(f"処理完了時刻: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 成功した会社の数によって終了コード設定
    if len(successful_companies) == len(COMPANIES):
        logger.info("すべての会社の年次報告書処理が成功しました！")
        sys.exit(0)
    elif len(successful_companies) > 0:
        logger.warning(f"一部の会社 ({len(successful_companies)}/{len(COMPANIES)}) の年次報告書処理が成功しました")
        sys.exit(1)
    else:
        logger.error("すべての会社の年次報告書処理が失敗しました")
        sys.exit(2)

if __name__ == "__main__":
    main()
```