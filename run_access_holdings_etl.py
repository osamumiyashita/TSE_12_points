#!/usr/bin/env python3
"""
Access Holdings (7042) 完全ETLパイプライン実行スクリプト
作成日: 2025-12-14
目的: CSVダウンロードからPostgreSQLインポートまでの完全自動化

実行手順:
1. EDINETからAccess HoldingsのすべてのCSVファイルをダウンロード
2. ZIPファイルを解凍してCSVを抽出
3. PostgreSQLデータベースへインポート
4. 結果レポート生成
"""

import os
import sys
import subprocess
import logging
import time
from pathlib import Path
from datetime import datetime
import json

# ログ設定
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(log_dir / f'etl_pipeline_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)


class AccessHoldingsETLPipeline:
    """Access Holdings ETLパイプライン管理クラス"""

    def __init__(self):
        self.base_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
        self.download_script = self.base_dir / "download_access_holdings_all_csvs.py"
        self.import_script = self.base_dir / "import_access_holdings_to_postgres.py"
        self.download_dir = None
        self.pipeline_stats = {
            'start_time': None,
            'end_time': None,
            'download_success': False,
            'import_success': False,
            'total_files': 0,
            'total_records': 0,
            'errors': []
        }

    def check_prerequisites(self) -> bool:
        """前提条件をチェック"""
        logger.info("前提条件をチェック中...")

        # スクリプトの存在確認
        if not self.download_script.exists():
            logger.error(f"ダウンロードスクリプトが見つかりません: {self.download_script}")
            return False

        if not self.import_script.exists():
            logger.error(f"インポートスクリプトが見つかりません: {self.import_script}")
            return False

        # Pythonモジュールのチェック
        required_modules = ['selenium', 'pandas', 'psycopg2', 'chardet']
        missing_modules = []

        for module in required_modules:
            try:
                __import__(module)
            except ImportError:
                missing_modules.append(module)

        if missing_modules:
            logger.error(f"必要なモジュールがインストールされていません: {', '.join(missing_modules)}")
            logger.info(f"インストールコマンド: pip install {' '.join(missing_modules)}")
            return False

        # PostgreSQL接続テスト
        try:
            import psycopg2
            conn = psycopg2.connect(
                host='localhost',
                port=5432,
                database='edinet',
                user='postgres',
                password='SecurePassword123!'
            )
            conn.close()
            logger.info("✓ PostgreSQL接続確認OK")
        except Exception as e:
            logger.error(f"PostgreSQL接続エラー: {e}")
            logger.info("PostgreSQLが起動していることを確認してください")
            return False

        logger.info("✓ すべての前提条件をクリア")
        return True

    def run_download_phase(self) -> bool:
        """ダウンロードフェーズを実行"""
        logger.info("\n" + "=" * 60)
        logger.info("フェーズ 1: CSVファイルダウンロード")
        logger.info("=" * 60)

        try:
            # ダウンロードスクリプトを実行
            result = subprocess.run(
                [sys.executable, str(self.download_script)],
                capture_output=True,
                text=True,
                timeout=1800  # 30分タイムアウト
            )

            if result.returncode == 0:
                logger.info("✓ ダウンロード完了")

                # ダウンロードディレクトリを特定
                download_base = self.base_dir / "edinet_downloads" / "access_holdings_7042"
                if download_base.exists():
                    dirs = sorted([d for d in download_base.iterdir() if d.is_dir()],
                                key=lambda x: x.stat().st_mtime, reverse=True)
                    if dirs:
                        self.download_dir = dirs[0]
                        logger.info(f"ダウンロードディレクトリ: {self.download_dir}")

                        # ファイル数をカウント
                        files = list(self.download_dir.glob("*"))
                        self.pipeline_stats['total_files'] = len(files)
                        logger.info(f"ダウンロードファイル数: {len(files)}")

                        return True

            logger.error(f"ダウンロードエラー: {result.stderr}")
            self.pipeline_stats['errors'].append(f"Download error: {result.stderr}")
            return False

        except subprocess.TimeoutExpired:
            logger.error("ダウンロードタイムアウト (30分)")
            self.pipeline_stats['errors'].append("Download timeout")
            return False

        except Exception as e:
            logger.error(f"ダウンロード実行エラー: {e}")
            self.pipeline_stats['errors'].append(f"Download exception: {e}")
            return False

    def run_import_phase(self) -> bool:
        """インポートフェーズを実行"""
        logger.info("\n" + "=" * 60)
        logger.info("フェーズ 2: PostgreSQLインポート")
        logger.info("=" * 60)

        if not self.download_dir:
            logger.error("ダウンロードディレクトリが設定されていません")
            return False

        try:
            # インポートスクリプトを実行
            result = subprocess.run(
                [sys.executable, str(self.import_script), str(self.download_dir)],
                capture_output=True,
                text=True,
                timeout=1800  # 30分タイムアウト
            )

            if result.returncode == 0:
                logger.info("✓ インポート完了")

                # 結果からレコード数を抽出（出力をパース）
                if "総レコード数:" in result.stdout:
                    for line in result.stdout.split('\n'):
                        if "総レコード数:" in line:
                            try:
                                records = int(line.split(':')[-1].strip())
                                self.pipeline_stats['total_records'] = records
                            except:
                                pass

                return True

            logger.error(f"インポートエラー: {result.stderr}")
            self.pipeline_stats['errors'].append(f"Import error: {result.stderr}")
            return False

        except subprocess.TimeoutExpired:
            logger.error("インポートタイムアウト (30分)")
            self.pipeline_stats['errors'].append("Import timeout")
            return False

        except Exception as e:
            logger.error(f"インポート実行エラー: {e}")
            self.pipeline_stats['errors'].append(f"Import exception: {e}")
            return False

    def generate_report(self):
        """実行レポートを生成"""
        logger.info("\n" + "=" * 60)
        logger.info("ETLパイプライン実行レポート")
        logger.info("=" * 60)

        # 実行時間計算
        if self.pipeline_stats['start_time'] and self.pipeline_stats['end_time']:
            duration = self.pipeline_stats['end_time'] - self.pipeline_stats['start_time']
            duration_min = duration.total_seconds() / 60
            logger.info(f"実行時間: {duration_min:.2f} 分")

        # ステータス
        logger.info(f"\nステータス:")
        logger.info(f"  ダウンロード: {'成功' if self.pipeline_stats['download_success'] else '失敗'}")
        logger.info(f"  インポート: {'成功' if self.pipeline_stats['import_success'] else '失敗'}")

        # 統計
        logger.info(f"\n統計:")
        logger.info(f"  ダウンロードファイル数: {self.pipeline_stats['total_files']}")
        logger.info(f"  インポートレコード数: {self.pipeline_stats['total_records']}")

        # エラー
        if self.pipeline_stats['errors']:
            logger.info(f"\nエラー:")
            for error in self.pipeline_stats['errors']:
                logger.error(f"  - {error}")

        # レポートファイル保存
        if self.download_dir:
            report_file = self.download_dir / "etl_report.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                report_data = {
                    'company_code': '7042',
                    'company_name': 'Access Holdings',
                    'execution_date': datetime.now().isoformat(),
                    'pipeline_stats': {
                        **self.pipeline_stats,
                        'start_time': self.pipeline_stats['start_time'].isoformat() if self.pipeline_stats['start_time'] else None,
                        'end_time': self.pipeline_stats['end_time'].isoformat() if self.pipeline_stats['end_time'] else None
                    }
                }
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            logger.info(f"\nレポート保存: {report_file}")

    def run(self):
        """ETLパイプラインを実行"""
        logger.info("=" * 70)
        logger.info("Access Holdings (7042) ETLパイプライン開始")
        logger.info("=" * 70)

        self.pipeline_stats['start_time'] = datetime.now()

        try:
            # 前提条件チェック
            if not self.check_prerequisites():
                logger.error("前提条件チェック失敗。実行を中止します。")
                return False

            # ダウンロードフェーズ
            if self.run_download_phase():
                self.pipeline_stats['download_success'] = True

                # インポートフェーズ
                if self.run_import_phase():
                    self.pipeline_stats['import_success'] = True

                    logger.info("\n✅ ETLパイプライン正常完了")
                else:
                    logger.error("\n❌ インポートフェーズ失敗")
            else:
                logger.error("\n❌ ダウンロードフェーズ失敗")

        except KeyboardInterrupt:
            logger.warning("\nユーザーによる中断")
            self.pipeline_stats['errors'].append("User interrupted")

        except Exception as e:
            logger.error(f"\n予期しないエラー: {e}", exc_info=True)
            self.pipeline_stats['errors'].append(f"Unexpected error: {e}")

        finally:
            self.pipeline_stats['end_time'] = datetime.now()
            self.generate_report()

        return self.pipeline_stats['download_success'] and self.pipeline_stats['import_success']


def main():
    """メイン関数"""
    pipeline = AccessHoldingsETLPipeline()
    success = pipeline.run()

    # 終了コード
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()