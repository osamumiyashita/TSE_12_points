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