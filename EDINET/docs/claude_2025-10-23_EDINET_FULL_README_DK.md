# EDINET 有価証券報告書 → PostgreSQL 全量取得システム

## 概要

EDINET API v2を使用して、**全上場企業の有価証券報告書を自動取得し、PostgreSQLデータベースに格納する**完全統合システムです。

### 主な機能

- ✅ **全上場企業対応**：EDINETコードリストから全上場企業を自動取得
- ✅ **増分更新**：seqNumberによる効率的な日次増分取得
- ✅ **IFRS/日本基準両対応**：会計基準の違いを自動正規化
- ✅ **状態追跡**：閲覧期間満了、取下げ、不開示、職員修正などの状態変化を追跡
- ✅ **CSV優先取得**：type=5（CSV）を優先、type=1（XBRL）をフォールバック
- ✅ **Content-Type検証**：EDINET APIの推奨方法でレスポンス検証
- ✅ **L1/L2キャッシュ**：データベース内キャッシュ＋ファイルキャッシュで効率化

## システム構成

### コンポーネント

```
┌─────────────────────────────────────────────────────────┐
│  1. Code Dictionary Loader (コード辞書ローダー)          │
│     - EDINETコードリスト取得                             │
│     - コード集約履歴管理                                 │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  2. Daily Incremental Crawler (日次増分クローラー)       │
│     - seqNumber追跡による増分取得                       │
│     - 当日分：1-5分間隔でポーリング                      │
│     - 過去分：日次確定後の再走査                         │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  3. Document Fetcher (書類取得)                          │
│     - type=5 (CSV) 優先取得                             │
│     - type=1 (XBRL) フォールバック                      │
│     - Content-Type厳格検証                              │
│     - L2キャッシュ（ZIPファイル保存）                    │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  4. Parser (解析)                                        │
│     - CSV解析（XBRL_TO_CSV）                            │
│     - XBRL解析（簡易版）                                │
│     - 生データ保存（t_fact_raw）                         │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  5. Normalizer (正規化)                                  │
│     - IFRS/JGAAP QNameマッピング                        │
│     - 標準指標への変換                                   │
│     - 正規化データ保存（t_fact_norm）                    │
└─────────────────────────────────────────────────────────┘
```

### データベーススキーマ

#### マスタテーブル

- **m_filer**：提出者マスタ（EDINETコード、証券コード、法人番号）
- **m_edinet_code_aggregation**：コード集約履歴（廃止→継続マッピング）

#### メタデータテーブル

- **t_filing**：書類メタデータ（documents.jsonの内容）
- **t_report**：有報単位のサマリ（会計年度、会計基準等）
- **t_document_status**：処理ステータス管理

#### データテーブル

- **t_fact_raw**：XBRL/CSVからの生データ
- **t_fact_norm**：正規化済み代表指標データ

#### キャッシュテーブル

- **t_cache_l1**：L1キャッシュ（最大seqNumber等）

#### ビュー

- **v_latest_reports**：企業・年度ごとの最新有報
- **v_kpi_timeseries**：主要KPIの時系列ビュー

## セットアップ

### 前提条件

- Python 3.8以上
- PostgreSQL 16以上
- Docker & Docker Compose（推奨）
- EDINET APIキー（要申請）

### 1. PostgreSQL起動

```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL"

# Docker Compose起動
docker-compose -f claude_2025-01-13_docker-compose.yml up -d

# データベース初期化
docker exec -i edinet_postgres psql -U postgres -d edinet < init/claude_2025-10-23_edinet_full_schema.sql
```

### 2. Python環境セットアップ

```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

# 仮想環境作成（推奨）
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 依存パッケージインストール
pip install -r claude_2025-10-23_requirements.txt
```

### 3. 環境変数設定

`.env`ファイルを作成：

```bash
# PostgreSQL設定
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=edinet
POSTGRES_USER=postgres
POSTGRES_PASSWORD=SecurePassword123!

# EDINET API設定
EDINET_SUBSCRIPTION_KEY=your_edinet_api_key_here
```

**重要**：EDINET APIキーは、[EDINET](https://disclosure2.edinet-fsa.go.jp/)でアカウント作成後、API利用申請で取得してください。

### 4. コード辞書ロード

```bash
python claude_2025-10-23_edinet_code_loader.py
```

これにより：
- EDINETコードリスト（全提出者情報）
- コード集約一覧（廃止→継続マッピング）

が`m_filer`および`m_edinet_code_aggregation`テーブルに格納されます。

## 使い方

### 基本ワークフロー

#### ステップ1：メタデータ収集（Crawler）

```bash
python claude_2025-10-23_edinet_crawler.py
```

オプション選択：
1. **Current day incremental update**：当日分の増分更新
2. **Past days confirmation scan**：過去7日間の確定スキャン
3. **Date range crawl**：特定期間の一括取得（初回バックフィル用）

推奨運用：
- 平日営業時間：オプション1を1-5分間隔で実行（cronまたはタスクスケジューラ）
- 毎日00:15 JST：オプション2で前日までの確定スキャン

#### ステップ2：書類取得・解析（Full System）

```bash
python claude_2025-10-23_edinet_full_system.py
```

処理内容：
1. `t_document_status`から`fetch_status='pending'`の書類を取得
2. CSV優先でダウンロード（type=5 → type=1）
3. 解析してXBRL/CSVから財務データ抽出
4. `t_fact_raw`に生データ保存
5. IFRS/JGAAPマッピングで正規化し`t_fact_norm`に保存

### 定期実行（推奨）

#### Windows タスクスケジューラ

```xml
<!-- 当日増分（5分おき、平日9:00-18:00） -->
タスク名: EDINET_Incremental_Update
トリガー: 平日 9:00-18:00 5分間隔
アクション: python claude_2025-10-23_edinet_crawler.py
引数: --mode current_day

<!-- 日次確定（毎日0:15） -->
タスク名: EDINET_Daily_Confirmation
トリガー: 毎日 0:15
アクション: python claude_2025-10-23_edinet_crawler.py
引数: --mode past_days --days 7

<!-- 書類取得・解析（1時間おき） -->
タスク名: EDINET_Process_Documents
トリガー: 毎日 1時間おき
アクション: python claude_2025-10-23_edinet_full_system.py
引数: --batch 50
```

#### Linux cron

```cron
# 当日増分（5分おき、平日9:00-18:00）
*/5 9-18 * * 1-5 cd /path/to/ranking && python claude_2025-10-23_edinet_crawler.py --mode current_day

# 日次確定（毎日0:15）
15 0 * * * cd /path/to/ranking && python claude_2025-10-23_edinet_crawler.py --mode past_days --days 7

# 書類取得・解析（1時間おき）
0 * * * * cd /path/to/ranking && python claude_2025-10-23_edinet_full_system.py --batch 50
```

## データ取得

### SQL例：主要KPI時系列

```sql
-- 特定企業の時系列データ
SELECT * FROM v_kpi_timeseries
WHERE sec_code = '1926'  -- ライト工業
ORDER BY fiscal_year DESC;

-- 全上場企業の最新決算
SELECT
    f.sec_code,
    f.filer_name,
    n.fiscal_year,
    MAX(CASE WHEN n.metric = 'revenue' THEN n.amount_numeric END) / 1000000 as revenue_millions,
    MAX(CASE WHEN n.metric = 'op_income' THEN n.amount_numeric END) / 1000000 as op_income_millions,
    MAX(CASE WHEN n.metric = 'profit_attrib_parent' THEN n.amount_numeric END) / 1000000 as net_income_millions
FROM t_fact_norm n
JOIN m_filer f ON n.edinet_code = f.edinet_code
WHERE f.listed_flag = TRUE
AND n.fiscal_year = 2024
GROUP BY f.sec_code, f.filer_name, n.fiscal_year
ORDER BY revenue_millions DESC NULLS LAST;

-- 業種別集計
SELECT
    f.industry_code,
    COUNT(DISTINCT n.edinet_code) as company_count,
    AVG(CASE WHEN n.metric = 'revenue' THEN n.amount_numeric END) / 1000000 as avg_revenue_millions
FROM t_fact_norm n
JOIN m_filer f ON n.edinet_code = f.edinet_code
WHERE f.listed_flag = TRUE
AND n.fiscal_year = 2024
AND n.metric = 'revenue'
GROUP BY f.industry_code
ORDER BY avg_revenue_millions DESC;
```

### Python API例

```python
import psycopg2
import pandas as pd

# 接続
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="edinet",
    user="postgres",
    password="SecurePassword123!"
)

# データ取得
df = pd.read_sql("""
    SELECT * FROM v_kpi_timeseries
    WHERE fiscal_year >= 2020
    ORDER BY edinet_code, fiscal_year
""", conn)

# 分析
print(df.groupby('fiscal_year')['revenue'].describe())

# グラフ化
import matplotlib.pyplot as plt

company_df = df[df['sec_code'] == '1926']
plt.plot(company_df['fiscal_year'], company_df['revenue'] / 1e6)
plt.title('Revenue Trend (Millions JPY)')
plt.xlabel('Fiscal Year')
plt.ylabel('Revenue (M JPY)')
plt.show()
```

## トラブルシューティング

### APIエラー

**Q: "Subscription-Key not valid" エラー**

A: `.env`ファイルの`EDINET_SUBSCRIPTION_KEY`を確認してください。APIキーは[EDINETマイページ](https://disclosure2.edinet-fsa.go.jp/)で取得できます。

**Q: "HTTP 429 Too Many Requests"**

A: APIレート制限に達しました。`EDINET_API['rate_limit_delay']`を増やしてください（デフォルト1秒）。

### データベースエラー

**Q: "relation does not exist"**

A: スキーマが作成されていません：

```bash
docker exec -i edinet_postgres psql -U postgres -d edinet < init/claude_2025-10-23_edinet_full_schema.sql
```

**Q: "connection refused"**

A: PostgreSQLが起動していません：

```bash
docker-compose -f claude_2025-01-13_docker-compose.yml up -d
docker ps  # edinet_postgresが起動しているか確認
```

### パフォーマンス

**Q: 解析が遅い**

A: バッチサイズを調整してください：

```bash
python claude_2025-10-23_edinet_full_system.py
# "How many documents to process?" → 小さい値（5-10）から開始
```

**Q: データベースが重い**

A: インデックスが作成されているか確認：

```sql
-- インデックス一覧
SELECT tablename, indexname FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

## 運用上の注意点

### EDINET API仕様準拠

- **CORS禁止**：ブラウザからの直接呼び出し不可（必ずサーバサイドで実行）
- **TLS 1.2+必須**：古いシステムでは動作しない可能性
- **GET のみ**：POST/PUT/DELETE は使用不可

### データの完全性

- **閲覧期間満了（legal_status='0'）**：取得不可、メタデータのみ保持
- **取下げ（withdrawal_status='2'）**：メタデータがnull化される
- **不開示（disclosure_status='2'）**：PDF のみ、XBRL/CSV 取得不可
- **職員修正（docinfo_edit_status='1'/'2'）**：メタデータのみ修正、本文は同一

### バックアップ

定期的にデータベースバックアップを取得：

```bash
# ダンプ作成
docker exec edinet_postgres pg_dump -U postgres edinet > edinet_backup_$(date +%Y%m%d).sql

# リストア
docker exec -i edinet_postgres psql -U postgres edinet < edinet_backup_20251023.sql
```

## 参考資料

- [EDINET API v2 仕様書](https://disclosure2.edinet-fsa.go.jp/static/help/APIDocument/ESE140206.pdf)
- [EDINET トップページ](https://disclosure2.edinet-fsa.go.jp/)
- [EDINET コードリスト](https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelists/EdinetcodeDlInfo.zip)

## ライセンスと免責

本システムは教育・研究目的で作成されています。EDINETの利用規約を遵守してください：
- [EDINET 利用規約](https://disclosure2.edinet-fsa.go.jp/static/help/Terms.html)

## 作成日

2025-10-23

## サポート

問題が発生した場合は、ログファイル（`cache/logs/edinet_full_*.log`）を確認してください。
