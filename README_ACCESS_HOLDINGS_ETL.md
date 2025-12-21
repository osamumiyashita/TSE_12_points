# Access Holdings (7042) EDINET CSV ETL システム

## 概要
このシステムは、Access Holdings (証券コード: 7042) のEDINETから全ての利用可能なCSVファイルをダウンロードし、PostgreSQLデータベースへインポートする完全自動化ETLパイプラインです。

作成日: 2025-12-14

## システム構成

### 1. ダウンロードモジュール (`download_access_holdings_all_csvs.py`)
- EDINETページから全ての書類を検索
- 利用可能な全CSVファイルをダウンロード
- ZIPファイルの自動解凍
- メタデータ記録

### 2. インポートモジュール (`import_access_holdings_to_postgres.py`)
- CSVファイルをPostgreSQLへインポート
- 日本語カラムから英語カラムへの自動マッピング
- エンコーディング自動検出 (UTF-16, UTF-8, Shift-JIS対応)
- バッチ処理による効率的なインポート

### 3. パイプライン実行 (`run_access_holdings_etl.py`)
- ダウンロードとインポートの統合実行
- エラーハンドリングとリトライ
- 実行レポート生成

## 必要条件

### ソフトウェア要件
- Python 3.7以上
- PostgreSQL 12以上
- Chrome/Chromiumブラウザ
- ChromeDriver (Seleniumで自動ダウンロード)

### Pythonパッケージ
```bash
pip install selenium pandas psycopg2-binary chardet
```

### PostgreSQL設定
```
Host: localhost
Port: 5432
Database: edinet
User: postgres
Password: SecurePassword123!
```

## データベース構造

### `edinet.financial_data_jp` テーブル
```sql
CREATE TABLE edinet.financial_data_jp (
    id SERIAL PRIMARY KEY,
    company_code TEXT,              -- 証券コード (7042)
    edinet_code TEXT,               -- EDINETコード
    fiscal_year_end DATE,           -- 会計年度末
    submission_date DATE,           -- 提出日
    element_id TEXT,                -- 要素ID
    item_name_jp TEXT,              -- 項目名（日本語）
    context_id TEXT,                -- コンテキストID
    relative_year TEXT,             -- 相対年度
    consolidated_individual TEXT,   -- 連結・個別
    period_instant TEXT,            -- 期間・時点
    unit_id TEXT,                   -- ユニットID
    unit TEXT,                      -- 単位
    value TEXT,                     -- 値
    source_file TEXT,               -- ソースファイル名
    import_timestamp TIMESTAMP,     -- インポート日時
    last_updated TIMESTAMP          -- 更新日時
);
```

## 使用方法

### 方法1: バッチファイル実行（推奨）
```batch
run_access_holdings_etl.bat
```

### 方法2: Python直接実行
```bash
# 完全パイプライン実行
python run_access_holdings_etl.py

# 個別実行
python download_access_holdings_all_csvs.py
python import_access_holdings_to_postgres.py [ダウンロードディレクトリ]
```

### 方法3: 直接URLアクセス
ブラウザで以下のURLにアクセスすると、Access Holdingsの書類一覧が表示されます：
```
https://disclosure2.edinet-fsa.go.jp/WEEE0030.aspx?bXVsPTcwNDImY3RmPW9mZiZmbHM9b24mbHByPW9mZiZycHI9b2ZmJm90aD1vZmYmeWVyPSZtb249JnBmcz03JnNlcj0xJnBhZz0xJnNvcj0y
```

## ファイル構造

```
ranking/
├── download_access_holdings_all_csvs.py    # CSVダウンローダー
├── import_access_holdings_to_postgres.py   # PostgreSQLインポーター
├── run_access_holdings_etl.py             # ETLパイプライン実行
├── run_access_holdings_etl.bat            # Windows用バッチファイル
├── logs/                                   # ログファイル保存先
└── edinet_downloads/
    └── access_holdings_7042/
        └── YYYYMMDD_HHMMSS/               # タイムスタンプ付きディレクトリ
            ├── *.csv                       # ダウンロードしたCSVファイル
            ├── *.zip                       # ダウンロードしたZIPファイル
            ├── extracted_*/                # 解凍されたファイル
            ├── download_metadata.json      # ダウンロードメタデータ
            └── etl_report.json            # ETL実行レポート
```

## 処理フロー

1. **初期化**
   - 前提条件チェック
   - データベース接続確認

2. **ダウンロード**
   - EDINETページへアクセス
   - 全書類リンクを収集
   - CSVファイルをダウンロード
   - ZIPファイルを解凍

3. **インポート**
   - エンコーディング検出
   - カラムマッピング適用
   - PostgreSQLへバッチ挿入
   - インポートログ記録

4. **レポート**
   - 実行統計生成
   - エラーログ記録
   - JSONレポート保存

## トラブルシューティング

### エラー: Seleniumドライバーが見つからない
```bash
# ChromeDriverを手動でインストール
pip install --upgrade selenium
```

### エラー: PostgreSQL接続失敗
```bash
# PostgreSQLサービス確認
pg_ctl status -D "C:\Program Files\PostgreSQL\15\data"

# データベース作成
createdb -U postgres edinet
```

### エラー: エンコーディングエラー
CSVファイルのエンコーディングは自動検出されますが、問題がある場合は手動で指定：
```python
# import_access_holdings_to_postgres.py 内で
encoding = 'utf-16'  # または 'shift-jis'
```

## 監視とログ

### ログファイル
- `logs/etl_pipeline_YYYYMMDD_HHMMSS.log` - パイプライン実行ログ
- `edinet_download_YYYYMMDD_HHMMSS.log` - ダウンロードログ
- `postgres_import_YYYYMMDD_HHMMSS.log` - インポートログ

### データベース確認
```sql
-- インポート状況確認
SELECT COUNT(*) FROM edinet.financial_data_jp WHERE company_code = '7042';

-- インポートログ確認
SELECT * FROM edinet.import_log
WHERE company_code = '7042'
ORDER BY completed_at DESC LIMIT 10;

-- データサンプル確認
SELECT * FROM edinet.financial_data_jp
WHERE company_code = '7042'
LIMIT 100;
```

## 注意事項

1. **実行時間**: 完全実行には30分〜1時間程度かかる場合があります
2. **ディスク容量**: 1社分で数GB必要な場合があります
3. **ネットワーク**: 安定したインターネット接続が必要です
4. **並行実行**: 複数の会社を同時に処理する場合は、別々のセッションで実行してください

## カスタマイズ

### 他の会社への適用
`download_access_holdings_all_csvs.py` 内の定数を変更：
```python
COMPANY_CODE = "7042"  # 変更する
COMPANY_NAME = "Access Holdings"  # 変更する
```

### ダウンロード先の変更
```python
DOWNLOAD_BASE_DIR = Path(r"C:\your\path\here")
```

## ライセンス
内部使用のみ

## サポート
問題が発生した場合は、ログファイルを確認して詳細なエラー情報を取得してください。