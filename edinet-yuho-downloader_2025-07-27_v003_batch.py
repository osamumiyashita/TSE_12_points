#!/usr/bin/env python3
"""
EDINET 年次報告書バッチ処理ツール v003
複数の会社の年次報告書を一括で処理（ダウンロード → 解凍 → 抽出）

重要な改善点:
- 年次報告書 (jpcrp030000-asr-001) のみを対象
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
logger = logging.getLogger('EDINET_BATCH_v003')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# スクリプトのパス
BASE_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
DOWNLOAD_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v003.py")
UNZIP_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v003_unzip.py")
EXTRACT_SCRIPT = os.path.join(BASE_DIR, "edinet-yuho-downloader_2025-07-27_v003_extract.py")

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
    logger.info("EDINET 年次報告書バッチ処理 v003 を開始します")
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