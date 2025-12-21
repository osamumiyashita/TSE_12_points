# EDINET全量取得システム クイックスタートガイド

## 🚀 5分でスタート

### 前提条件チェック

- [ ] Python 3.8以上インストール済み
- [ ] Docker Desktop インストール済み（PostgreSQL用）
- [ ] EDINET APIキー取得済み（[こちら](https://disclosure2.edinet-fsa.go.jp/)）

### ステップ1：PostgreSQL起動（2分）

```bash
# PostgreSQLディレクトリに移動
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL"

# Docker起動
docker-compose -f claude_2025-01-13_docker-compose.yml up -d

# 接続確認
docker exec -it edinet_postgres psql -U postgres -d edinet -c "SELECT version();"
```

✅ バージョン情報が表示されればOK

### ステップ2：データベース初期化（1分）

```bash
# スキーマ作成
docker exec -i edinet_postgres psql -U postgres -d edinet < init/claude_2025-10-23_edinet_full_schema.sql

# 確認
docker exec -it edinet_postgres psql -U postgres -d edinet -c "\dt"
```

✅ テーブル一覧が表示されればOK

### ステップ3：Python環境セットアップ（1分）

```bash
# プロジェクトディレクトリに移動
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

# 依存パッケージインストール
pip install -r claude_2025-10-23_requirements.txt
```

### ステップ4：環境設定（1分）

```bash
# .envファイル作成
copy claude_2025-10-23_env_example.txt .env

# メモ帳で編集
notepad .env
```

**重要**：`EDINET_SUBSCRIPTION_KEY=` にあなたのAPIキーを設定

```env
EDINET_SUBSCRIPTION_KEY=ここにあなたのAPIキーを貼り付け
```

保存して閉じる。

### ステップ5：コード辞書ロード（3-5分）

```bash
python claude_2025-10-23_edinet_code_loader.py
```

✅ "Total filers in database: 約40,000件" のような表示が出ればOK

### ステップ6：データ取得開始！

#### A. テスト実行（1社だけ取得）

```bash
# 過去1週間のメタデータ取得
python claude_2025-10-23_edinet_crawler.py
# 選択: 3 (Date range crawl)
# Start date: 2024-06-01
# End date: 2024-06-30

# 取得した書類を処理
python claude_2025-10-23_edinet_full_system.py
# How many documents to process? 1
```

#### B. 本格運用（全社取得）

```bash
# 1. 過去1年分のメタデータ取得（初回のみ、時間がかかります）
python claude_2025-10-23_edinet_crawler.py
# 選択: 3 (Date range crawl)
# Start date: 2024-01-01
# End date: 2024-12-31

# 2. 書類取得・解析（バッチ処理）
python claude_2025-10-23_edinet_full_system.py
# How many documents to process? 50
```

**注意**：初回取得は時間がかかります（数時間～数日）。中断してもデータは保存されているので、再実行すれば続きから処理されます。

## 📊 データ確認

### pgAdminでブラウザから確認

```
http://localhost:5050
```

ログイン：
- Email: `admin@example.com`
- Password: `AdminPassword123!`

### SQLで直接確認

```bash
docker exec -it edinet_postgres psql -U postgres -d edinet
```

```sql
-- 取得済み企業数
SELECT COUNT(DISTINCT edinet_code) FROM t_filing;

-- 処理状況
SELECT
    fetch_status,
    COUNT(*) as count
FROM t_document_status
GROUP BY fetch_status;

-- 最新データ確認
SELECT * FROM v_latest_reports LIMIT 10;

-- KPIデータ確認
SELECT * FROM v_kpi_timeseries
WHERE sec_code = '1926'  -- ライト工業
ORDER BY fiscal_year DESC;
```

## 🔄 定期実行設定

### 毎日自動実行したい場合

#### Windows：タスクスケジューラ

1. タスクスケジューラを開く
2. 「基本タスクの作成」
3. トリガー：毎日 0:15
4. 操作：プログラムの起動
   - プログラム：`python`
   - 引数：`claude_2025-10-23_edinet_crawler.py`
   - 開始：`G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking`

5. もう1つタスク作成：書類処理
   - トリガー：毎日 1時間おき
   - プログラム：`python`
   - 引数：`claude_2025-10-23_edinet_full_system.py --batch 50`

## ⚠️ トラブルシューティング

### エラー：psycopg2が見つからない

```bash
pip install psycopg2-binary
```

### エラー：PostgreSQLに接続できない

```bash
# Dockerが起動しているか確認
docker ps

# PostgreSQLコンテナが見当たらない場合
docker-compose -f claude_2025-01-13_docker-compose.yml up -d
```

### エラー：EDINET API エラー

- APIキーが正しいか `.env` を確認
- EDINET側でAPIが停止していないか確認
- レート制限に達していないか確認（1秒間隔で自動調整されます）

## 📈 次のステップ

1. ✅ システム動作確認完了
2. 📊 データ分析・可視化（Pandas, Matplotlib等）
3. 🔄 定期実行設定
4. 📦 データエクスポート（CSV, Excel等）
5. 🌐 WebアプリケーションやBIツール連携

詳細は `claude_2025-10-23_EDINET_FULL_README.md` を参照してください。

---

**作成日**: 2025-10-23
**サポート**: ログファイル `cache/logs/edinet_full_*.log` を確認
