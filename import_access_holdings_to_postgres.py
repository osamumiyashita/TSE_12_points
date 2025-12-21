#!/usr/bin/env python3
"""
Access Holdings CSVデータ PostgreSQL インポーター
作成日: 2025-12-14
目的: ダウンロードしたAccess Holdings のCSVファイルをPostgreSQLへインポート

データベース構造（execution plan準拠）:
- edinet.financial_data_jp テーブルへインポート
- 日本語カラムを英語カラム名にマッピング
"""

import os
import sys
import logging
import json
import pandas as pd
import psycopg2
from psycopg2 import sql
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import chardet
import re

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'postgres_import_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)

# データベース設定（execution planから）
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

# カラムマッピング（execution plan準拠）
COLUMN_MAPPING = {
    '要素ID': 'element_id',
    '項目名': 'item_name_jp',
    'コンテキストID': 'context_id',
    '相対年度': 'relative_year',
    '連結・個別': 'consolidated_individual',
    '期間・時点': 'period_instant',
    'ユニットID': 'unit_id',
    '単位': 'unit',
    '値': 'value'
}


class AccessHoldingsPostgresImporter:
    """Access Holdings データをPostgreSQLへインポートするクラス"""

    def __init__(self, csv_directory: str):
        self.csv_directory = Path(csv_directory)
        self.conn = None
        self.cursor = None
        self.company_code = "7042"
        self.company_name = "Access Holdings"
        self.import_stats = {
            'total_files': 0,
            'successful_files': 0,
            'failed_files': 0,
            'total_records': 0,
            'skipped_records': 0
        }

    def connect_database(self) -> bool:
        """データベースへ接続"""
        try:
            logger.info("PostgreSQLへ接続中...")
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()

            # バージョン確認
            self.cursor.execute("SELECT version()")
            version = self.cursor.fetchone()[0]
            logger.info(f"接続成功: {version[:50]}...")

            return True

        except Exception as e:
            logger.error(f"データベース接続エラー: {e}")
            return False

    def create_schema_and_tables(self):
        """スキーマとテーブルを作成（存在しない場合）"""
        try:
            logger.info("スキーマとテーブルを確認/作成中...")

            # edinetスキーマ作成
            self.cursor.execute("CREATE SCHEMA IF NOT EXISTS edinet")

            # financial_data_jpテーブル作成
            create_table_query = """
            CREATE TABLE IF NOT EXISTS edinet.financial_data_jp (
                id SERIAL PRIMARY KEY,
                company_code TEXT,
                edinet_code TEXT,
                fiscal_year_end DATE,
                submission_date DATE,

                -- CSV columns (English names with Japanese annotations)
                element_id TEXT,                    -- 要素ID
                item_name_jp TEXT,                  -- 項目名
                context_id TEXT,                    -- コンテキストID
                relative_year TEXT,                 -- 相対年度
                consolidated_individual TEXT,       -- 連結・個別
                period_instant TEXT,                -- 期間・時点
                unit_id TEXT,                       -- ユニットID
                unit TEXT,                          -- 単位
                value TEXT,                         -- 値

                -- Metadata
                source_file TEXT,
                import_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            self.cursor.execute(create_table_query)

            # インデックス作成
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_financial_data_jp_company ON edinet.financial_data_jp(company_code)",
                "CREATE INDEX IF NOT EXISTS idx_financial_data_jp_edinet ON edinet.financial_data_jp(edinet_code)",
                "CREATE INDEX IF NOT EXISTS idx_financial_data_jp_element ON edinet.financial_data_jp(element_id)",
                "CREATE INDEX IF NOT EXISTS idx_financial_data_jp_item ON edinet.financial_data_jp(item_name_jp)",
                "CREATE INDEX IF NOT EXISTS idx_financial_data_jp_date ON edinet.financial_data_jp(submission_date)"
            ]

            for idx_query in indexes:
                self.cursor.execute(idx_query)

            # import_logテーブル作成
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS edinet.import_log (
                    id SERIAL PRIMARY KEY,
                    company_code TEXT,
                    file_path TEXT,
                    file_size BIGINT,
                    records_imported INTEGER,
                    import_status TEXT,
                    error_message TEXT,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            self.conn.commit()
            logger.info("テーブル作成/確認完了")

        except Exception as e:
            logger.error(f"テーブル作成エラー: {e}")
            self.conn.rollback()
            raise

    def detect_encoding(self, file_path: Path) -> str:
        """ファイルのエンコーディングを検出"""
        encodings_to_try = ['utf-16', 'utf-8', 'shift-jis', 'cp932', 'euc-jp']

        # chardetで自動検出
        try:
            with open(file_path, 'rb') as f:
                result = chardet.detect(f.read(100000))
                if result['confidence'] > 0.7:
                    detected = result['encoding']
                    if detected:
                        encodings_to_try.insert(0, detected)
        except:
            pass

        # 各エンコーディングを試す
        for encoding in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    f.read(1000)
                logger.info(f"  エンコーディング検出: {encoding}")
                return encoding
            except:
                continue

        return 'utf-8'  # デフォルト

    def extract_dates_from_filename(self, filename: str) -> Tuple[Optional[str], Optional[str]]:
        """ファイル名から日付情報を抽出"""
        # パターン例: jpcrp030000-asr-001_E00000-000_2024-03-31_01_2024-06-26.csv
        fiscal_year_end = None
        submission_date = None

        # 会計年度末日を抽出 (3番目の日付)
        fiscal_pattern = r'_(\d{4}-\d{2}-\d{2})_'
        fiscal_matches = re.findall(fiscal_pattern, filename)
        if fiscal_matches:
            fiscal_year_end = fiscal_matches[0]

        # 提出日を抽出 (最後の日付)
        submission_pattern = r'_(\d{4}-\d{2}-\d{2})(?:\.csv|$)'
        submission_matches = re.findall(submission_pattern, filename)
        if submission_matches:
            submission_date = submission_matches[-1]

        return fiscal_year_end, submission_date

    def extract_edinet_code_from_filename(self, filename: str) -> Optional[str]:
        """ファイル名からEDINETコードを抽出"""
        # パターン: E00000-000
        pattern = r'(E\d{5}-\d{3})'
        matches = re.findall(pattern, filename)
        if matches:
            return matches[0]
        return None

    def import_csv_file(self, csv_file: Path) -> int:
        """CSVファイルをインポート"""
        logger.info(f"インポート開始: {csv_file.name}")

        try:
            # エンコーディング検出
            encoding = self.detect_encoding(csv_file)

            # CSV読み込み
            df = pd.read_csv(csv_file, encoding=encoding, low_memory=False)
            logger.info(f"  行数: {len(df)}, カラム数: {len(df.columns)}")

            # 空のデータフレームチェック
            if df.empty:
                logger.warning(f"  空のファイル: {csv_file.name}")
                return 0

            # カラム名確認とマッピング
            original_columns = list(df.columns)
            logger.info(f"  元のカラム: {original_columns[:5]}...")  # 最初の5カラムを表示

            # 日本語カラムを英語にマッピング
            column_rename = {}
            for col in df.columns:
                if col in COLUMN_MAPPING:
                    column_rename[col] = COLUMN_MAPPING[col]

            if column_rename:
                df.rename(columns=column_rename, inplace=True)
                logger.info(f"  カラムマッピング適用: {len(column_rename)}カラム")

            # メタデータ抽出
            fiscal_year_end, submission_date = self.extract_dates_from_filename(csv_file.name)
            edinet_code = self.extract_edinet_code_from_filename(csv_file.name)

            # 追加カラム
            df['company_code'] = self.company_code
            df['edinet_code'] = edinet_code
            df['fiscal_year_end'] = fiscal_year_end
            df['submission_date'] = submission_date
            df['source_file'] = csv_file.name

            # NaNをNoneに変換
            df = df.where(pd.notnull(df), None)

            # データベースへ挿入
            records_imported = self._insert_dataframe(df, csv_file.name)

            # ログ記録
            self._log_import(csv_file, records_imported, 'success')

            logger.info(f"  ✓ インポート完了: {records_imported} レコード")
            return records_imported

        except Exception as e:
            logger.error(f"  ✗ インポートエラー: {e}")
            self._log_import(csv_file, 0, 'failed', str(e))
            return 0

    def _insert_dataframe(self, df: pd.DataFrame, source_file: str) -> int:
        """データフレームをデータベースへ挿入"""
        # 必要なカラムのみ選択
        db_columns = [
            'company_code', 'edinet_code', 'fiscal_year_end', 'submission_date',
            'element_id', 'item_name_jp', 'context_id', 'relative_year',
            'consolidated_individual', 'period_instant', 'unit_id', 'unit',
            'value', 'source_file'
        ]

        # 存在するカラムのみ選択
        available_columns = [col for col in db_columns if col in df.columns]
        df_to_insert = df[available_columns].copy()

        # バッチ挿入
        batch_size = 1000
        total_inserted = 0

        for i in range(0, len(df_to_insert), batch_size):
            batch = df_to_insert.iloc[i:i+batch_size]

            # INSERT文作成
            columns_str = ', '.join(available_columns)
            placeholders = ', '.join(['%s'] * len(available_columns))

            insert_query = f"""
                INSERT INTO edinet.financial_data_jp ({columns_str})
                VALUES ({placeholders})
                ON CONFLICT DO NOTHING
            """

            # バッチ実行
            try:
                for _, row in batch.iterrows():
                    values = [row[col] for col in available_columns]
                    self.cursor.execute(insert_query, values)

                self.conn.commit()
                total_inserted += len(batch)

                if (i + batch_size) % 10000 == 0:
                    logger.info(f"    進捗: {i + batch_size}/{len(df_to_insert)} レコード")

            except Exception as e:
                logger.error(f"    バッチ挿入エラー: {e}")
                self.conn.rollback()
                continue

        return total_inserted

    def _log_import(self, csv_file: Path, records: int, status: str, error: str = None):
        """インポートログを記録"""
        try:
            file_size = csv_file.stat().st_size

            insert_query = """
                INSERT INTO edinet.import_log
                (company_code, file_path, file_size, records_imported, import_status, error_message, started_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """

            self.cursor.execute(insert_query, (
                self.company_code,
                str(csv_file),
                file_size,
                records,
                status,
                error
            ))

            self.conn.commit()

        except Exception as e:
            logger.error(f"ログ記録エラー: {e}")

    def get_csv_files(self) -> List[Path]:
        """CSVファイルのリストを取得"""
        csv_files = []

        # 直接のCSVファイル
        csv_files.extend(self.csv_directory.glob("*.csv"))

        # extractedディレクトリ内のCSVファイル
        for extract_dir in self.csv_directory.glob("extracted_*"):
            csv_files.extend(extract_dir.rglob("*.csv"))

        # 重要なCSVファイルを優先
        priority_patterns = ['jpcrp030000-asr', 'jpcrp', 'jpaud']

        def get_priority(file_path):
            name = file_path.name.lower()
            for i, pattern in enumerate(priority_patterns):
                if pattern in name:
                    return i
            return len(priority_patterns)

        csv_files.sort(key=get_priority)

        return csv_files

    def show_import_summary(self):
        """インポートサマリーを表示"""
        logger.info("\n" + "=" * 60)
        logger.info("インポート完了サマリー")
        logger.info("=" * 60)
        logger.info(f"処理ファイル数: {self.import_stats['total_files']}")
        logger.info(f"成功: {self.import_stats['successful_files']}")
        logger.info(f"失敗: {self.import_stats['failed_files']}")
        logger.info(f"総レコード数: {self.import_stats['total_records']}")

        # データベース統計
        try:
            self.cursor.execute("""
                SELECT
                    COUNT(*) as total_records,
                    COUNT(DISTINCT element_id) as unique_elements,
                    COUNT(DISTINCT item_name_jp) as unique_items,
                    MIN(fiscal_year_end) as oldest_fiscal_year,
                    MAX(fiscal_year_end) as newest_fiscal_year
                FROM edinet.financial_data_jp
                WHERE company_code = %s
            """, (self.company_code,))

            stats = self.cursor.fetchone()

            logger.info("\nデータベース統計:")
            logger.info(f"  総レコード数: {stats[0]}")
            logger.info(f"  ユニーク要素数: {stats[1]}")
            logger.info(f"  ユニーク項目数: {stats[2]}")
            logger.info(f"  最古会計年度: {stats[3]}")
            logger.info(f"  最新会計年度: {stats[4]}")

        except Exception as e:
            logger.error(f"統計取得エラー: {e}")

    def run(self):
        """メイン実行処理"""
        logger.info("=" * 60)
        logger.info(f"Access Holdings データ PostgreSQL インポート開始")
        logger.info(f"ソースディレクトリ: {self.csv_directory}")
        logger.info("=" * 60)

        try:
            # データベース接続
            if not self.connect_database():
                logger.error("データベース接続失敗")
                return

            # スキーマとテーブル作成
            self.create_schema_and_tables()

            # CSVファイルリスト取得
            csv_files = self.get_csv_files()
            logger.info(f"処理対象CSVファイル: {len(csv_files)} 件")

            if not csv_files:
                logger.warning("CSVファイルが見つかりません")
                return

            # 各CSVファイルをインポート
            for idx, csv_file in enumerate(csv_files, 1):
                logger.info(f"\n[{idx}/{len(csv_files)}] {csv_file.name}")

                self.import_stats['total_files'] += 1

                records = self.import_csv_file(csv_file)

                if records > 0:
                    self.import_stats['successful_files'] += 1
                    self.import_stats['total_records'] += records
                else:
                    self.import_stats['failed_files'] += 1

            # サマリー表示
            self.show_import_summary()

        except Exception as e:
            logger.error(f"実行エラー: {e}", exc_info=True)

        finally:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
                logger.info("データベース接続を閉じました")


def main():
    """メイン関数"""
    if len(sys.argv) < 2:
        # 最新のダウンロードディレクトリを自動検出
        base_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\access_holdings_7042")

        if base_dir.exists():
            # 最新のディレクトリを選択
            dirs = sorted([d for d in base_dir.iterdir() if d.is_dir()],
                         key=lambda x: x.stat().st_mtime, reverse=True)
            if dirs:
                csv_directory = dirs[0]
                logger.info(f"最新ディレクトリを使用: {csv_directory}")
            else:
                print("使用方法: python import_access_holdings_to_postgres.py <CSVディレクトリ>")
                sys.exit(1)
        else:
            print("使用方法: python import_access_holdings_to_postgres.py <CSVディレクトリ>")
            sys.exit(1)
    else:
        csv_directory = sys.argv[1]

    importer = AccessHoldingsPostgresImporter(csv_directory)
    importer.run()


if __name__ == "__main__":
    main()