#!/usr/bin/env python3
"""
EDINET 有価証券報告書ダウンローダー - RIZAP 10年分
証券コード: 2928
期間: 2015-2024（過去10年分）
保存先: G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\2928_RIZAP\9999_AI\edinet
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
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('edinet_rizap_download.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('EDINET_RIZAP_10years')

# 設定
TICKER_CODE = "2928"
COMPANY_NAME = "RIZAP"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\2928_RIZAP\9999_AI\edinet"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# 過去10年分の検索期間（2015-2024）
SEARCH_PERIODS = [
    ("2024/01/01", "2024/12/31", "2024"),
    ("2023/01/01", "2023/12/31", "2023"),
    ("2022/01/01", "2022/12/31", "2022"),
    ("2021/01/01", "2021/12/31", "2021"),
    ("2020/01/01", "2020/12/31", "2020"),
    ("2019/01/01", "2019/12/31", "2019"),
    ("2018/01/01", "2018/12/31", "2018"),
    ("2017/01/01", "2017/12/31", "2017"),
    ("2016/01/01", "2016/12/31", "2016"),
    ("2015/01/01", "2015/12/31", "2015"),
]

DOWNLOAD_TIMEOUT = 60  # ダウンロード待機時間（秒）

def setup_driver():
    """既存のChromeセッションに接続 or 新規セッション作成"""
    logger.info("Chromeセッションをセットアップ中...")

    # まず既存セッションへの接続を試みる
    try:
        options = Options()
        options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        prefs = {
            "download.default_directory": DOWNLOAD_DIR,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "profile.default_content_settings.popups": 0,
        }
        options.add_experimental_option("prefs", prefs)

        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        logger.info("✓ 既存のChromeセッションに接続しました")
        return driver, None
    except Exception as e:
        logger.info(f"既存セッションへの接続失敗: {str(e)}")
        logger.info("新しいChromeセッションを作成します...")

        # 新規セッションを作成
        import uuid
        unique_id = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
        temp_user_data_dir = tempfile.mkdtemp(prefix=f'edinet_rizap_{unique_id}_')

        options = Options()
        options.add_argument(f'--user-data-dir={temp_user_data_dir}')
        options.add_argument('--remote-debugging-port=9223')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        prefs = {
            "download.default_directory": DOWNLOAD_DIR,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
        }
        options.add_experimental_option("prefs", prefs)

        try:
            driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(10)
            logger.info("✓ 新しいChromeセッションを作成しました")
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
            logger.warning(f"一時ディレクトリの削除に失敗: {str(e)}")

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
            logger.info(f"✓ ダウンロード完了: {len(zip_files)}件")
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
    """ZIPファイルが年次報告書（jpcrp030000-asr-001）を含むか検証"""
    try:
        with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            annual_report_files = [f for f in file_list if 'jpcrp030000-asr-001' in f and f.endswith('.csv')]

            if annual_report_files:
                logger.info(f"  ✓ 年次報告書CSVを確認: {annual_report_files[0]}")
                return True
            else:
                logger.warning(f"  × 年次報告書CSVが見つかりません")
                return False
    except Exception as e:
        logger.error(f"ZIPファイル検証エラー: {str(e)}")
        return False

def search_and_download_annual_report(driver, start_date, end_date, year_label):
    """指定期間で有価証券報告書を検索してダウンロード"""
    try:
        logger.info(f"\n{'='*70}")
        logger.info(f"📅 {year_label}年度の報告書を検索: {start_date} ～ {end_date}")
        logger.info(f"{'='*70}")

        # EDINETページにアクセス
        driver.get("https://disclosure2.edinet-fsa.go.jp/")
        time.sleep(2)

        # 検索条件入力
        search_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "W0018vD_KEYWORD"))
        )
        search_box.clear()
        search_box.send_keys(TICKER_CODE)
        logger.info(f"  証券コード入力: {TICKER_CODE}")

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
            logger.info("  有価証券報告書のみを選択")

        # 検索期間を設定
        try:
            start_date_field = driver.find_element(By.ID, "W0018vSTRDATE")
            start_date_field.clear()
            start_date_field.send_keys(start_date)

            end_date_field = driver.find_element(By.ID, "W0018vENDDATE")
            end_date_field.clear()
            end_date_field.send_keys(end_date)

            logger.info(f"  検索期間設定完了")
        except Exception as e:
            logger.warning(f"  検索期間設定失敗: {str(e)}")

        # 検索実行
        search_button = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "W0018BTNBTN_SEARCH"))
        )
        search_button.click()
        logger.info("  🔍 検索実行")
        time.sleep(4)

        # 検索結果を取得
        document_links = driver.find_elements(By.CSS_SELECTOR, "a[onclick*='TeishutsuShoruiClick']")
        logger.info(f"  検索結果: {len(document_links)}件")

        if len(document_links) == 0:
            logger.warning(f"  ⚠️ {year_label}年度の報告書が見つかりませんでした")
            return False, None

        # 有価証券報告書を探す（半期・四半期・訂正を除外）
        annual_reports = []
        for idx, doc_link in enumerate(document_links):
            doc_text = doc_link.text.strip()

            # 年次の有価証券報告書のみを対象とする
            if (doc_text.startswith("有価証券報告書") and
                "半期" not in doc_text and
                "四半期" not in doc_text and
                "訂正" not in doc_text and
                "臨時" not in doc_text):
                annual_reports.append((doc_link, doc_text))
                logger.info(f"  ✓ 年次報告書候補: {doc_text}")

        if not annual_reports:
            logger.warning(f"  ⚠️ {year_label}年度の年次報告書が見つかりませんでした")
            return False, None

        # 最初の年次報告書を選択
        target_link, target_text = annual_reports[0]
        logger.info(f"  📄 選択: {target_text}")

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
                    logger.info(f"  📥 CSVダウンロード開始...")
                    try:
                        link.click()
                        csv_downloaded = True
                        break
                    except Exception as e:
                        logger.warning(f"  CSVリンククリック失敗: {str(e)}")

        # 同じ行にCSVリンクがない場合は詳細ページに移動
        if not csv_downloaded:
            logger.info("  詳細ページに移動してCSVを探します")
            target_link.click()
            time.sleep(3)

            detail_csv_links = driver.find_elements(By.CSS_SELECTOR, "a[onclick*='CsvDownloadClick']")
            if detail_csv_links:
                detail_csv_links[0].click()
                logger.info("  📥 詳細ページでCSVダウンロード開始")
                csv_downloaded = True

        if not csv_downloaded:
            logger.error("  ❌ CSVダウンロードリンクが見つかりませんでした")
            return False, None

        # ダウンロード完了を待機
        downloaded_files = wait_for_download(original_files)

        if downloaded_files:
            downloaded_file = downloaded_files[0]
            full_path = os.path.join(DOWNLOAD_DIR, downloaded_file)

            # 年次報告書の内容を検証
            if verify_annual_report_content(full_path):
                # ファイル名を変更
                new_filename = f"{COMPANY_NAME}_{TICKER_CODE}_Yuho_{year_label}.zip"
                new_path = os.path.join(DOWNLOAD_DIR, new_filename)

                # 既に同名ファイルがある場合は上書き確認
                if os.path.exists(new_path):
                    logger.info(f"  既存ファイルを上書き: {new_filename}")
                    os.remove(new_path)

                os.rename(full_path, new_path)
                logger.info(f"  💾 保存完了: {new_filename}")
                return True, new_filename
            else:
                logger.warning(f"  ⚠️ ダウンロードされたファイルは年次報告書ではありません")
                try:
                    os.remove(full_path)
                except:
                    pass
                return False, None
        else:
            logger.error("  ❌ ファイルのダウンロードに失敗しました")
            return False, None

    except Exception as e:
        logger.error(f"  ❌ エラー発生: {str(e)}")
        return False, None

def download_10years_yuho():
    """RIZAP 10年分の有価証券報告書をダウンロード"""
    driver = None
    temp_user_data_dir = None

    downloaded_count = 0
    failed_years = []

    try:
        driver, temp_user_data_dir = setup_driver()

        logger.info("\n" + "="*70)
        logger.info(f"🏢 {COMPANY_NAME}（{TICKER_CODE}）過去10年分の有価証券報告書ダウンロード開始")
        logger.info(f"📁 保存先: {DOWNLOAD_DIR}")
        logger.info("="*70 + "\n")

        # 各年度ごとにダウンロード
        for start_date, end_date, year_label in SEARCH_PERIODS:
            success, filename = search_and_download_annual_report(
                driver, start_date, end_date, year_label
            )

            if success:
                downloaded_count += 1
                logger.info(f"  ✅ {year_label}年度: 成功")
            else:
                failed_years.append(year_label)
                logger.warning(f"  ⚠️ {year_label}年度: 取得できませんでした")

            # 次の検索前に少し待機
            time.sleep(3)

        # 最終結果
        logger.info("\n" + "="*70)
        logger.info("📊 ダウンロード結果")
        logger.info("="*70)
        logger.info(f"✅ 成功: {downloaded_count}/{len(SEARCH_PERIODS)}件")
        if failed_years:
            logger.info(f"⚠️ 失敗年度: {', '.join(failed_years)}")
        logger.info(f"📁 保存先: {DOWNLOAD_DIR}")
        logger.info("="*70 + "\n")

        return downloaded_count > 0

    except Exception as e:
        logger.error(f"❌ 処理中にエラーが発生: {str(e)}")
        return False
    finally:
        if driver:
            try:
                driver.quit()
                logger.info("ブラウザを終了しました")
            except:
                pass
        cleanup_temp_dir(temp_user_data_dir)

def main():
    """メイン関数"""
    logger.info(f"""
╔═══════════════════════════════════════════════════════════════════╗
║  EDINET 有価証券報告書ダウンローダー - RIZAP 10年分              ║
║  証券コード: {TICKER_CODE}                                              ║
║  期間: 2015-2024                                                  ║
╚═══════════════════════════════════════════════════════════════════╝
    """)

    success = download_10years_yuho()

    if success:
        logger.info("\n✅ ダウンロード処理が完了しました")
        sys.exit(0)
    else:
        logger.error("\n❌ ダウンロード処理が失敗しました")
        sys.exit(1)

if __name__ == "__main__":
    main()
