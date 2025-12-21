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