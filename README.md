# LSS Ranking System

Python 3.11とDockerを使用したデータ分析・Web開発環境です。

## 機能

- **データ分析環境**: pandas, numpy, matplotlib, seaborn, plotlyを搭載
- **Web開発**: FastAPIとFlaskに対応
- **開発ツール**: Jupyter Lab統合
- **Dockerコンテナ**: 開発環境の一貫性を保証
- **ホットリロード**: コード変更時の自動再起動

## 必要条件

- Docker Desktop (Windows/Mac) または Docker Engine (Linux)
- Docker Compose
- Git

## クイックスタート

### 1. 環境設定

```bash
# リポジトリのクローン（既存の場合はスキップ）
git clone <repository-url>
cd lss_ranking

# 環境変数ファイルの作成
cp .env.example .env

# .envファイルを編集して必要な設定を行う
```

### 2. Dockerイメージのビルドと起動

```bash
# 初回セットアップ
make setup

# コンテナの起動
make up
```

### 3. アクセス

- **FastAPI**: http://localhost:8000
- **API ドキュメント**: http://localhost:8000/docs
- **Jupyter Lab**: http://localhost:8888

## 使用方法

### 基本的なコマンド

```bash
# コンテナの起動
make up

# コンテナの停止
make down

# コンテナの再起動
make restart

# ログの表示
make logs

# コンテナ内でシェルを実行
make shell

# Jupyter Labの起動
make jupyter
```

### 開発コマンド

```bash
# テストの実行
make test

# カバレッジ付きテスト
make test-cov

# コードのリント
make lint

# コードのフォーマット
make format

# 不要ファイルの削除
make clean
```

## プロジェクト構造

```
lss_ranking/
├── app/                    # アプリケーションコード
│   ├── __init__.py
│   └── main.py            # FastAPIアプリケーション
├── notebooks/             # Jupyterノートブック
├── tests/                 # テストコード
├── .dockerignore          # Docker除外設定
├── .env.example           # 環境変数のサンプル
├── docker-compose.yml     # Docker Compose設定
├── Dockerfile             # Dockerイメージ定義
├── Makefile              # 便利なコマンド集
├── README.md             # このファイル
└── requirements.txt      # Python依存関係
```

## 開発ガイド

### 新しいPythonパッケージの追加

1. `requirements.txt`に追加
2. Dockerイメージを再ビルド: `make build`
3. コンテナを再起動: `make restart`

### Jupyter Notebookでの作業

1. `make jupyter`でJupyter Labを起動
2. ブラウザでhttp://localhost:8888にアクセス
3. トークンは`.env`ファイルの`JUPYTER_TOKEN`を使用

### APIエンドポイントの追加

`app/main.py`を編集してFastAPIルートを追加。ホットリロードにより自動的に反映されます。

## トラブルシューティング

### ポートが使用中の場合

```bash
# 使用中のポートを確認
docker ps

# 該当するコンテナを停止
docker stop <container_id>
```

### ビルドエラーの場合

```bash
# キャッシュを無視してビルド
docker-compose build --no-cache
```

### パーミッションエラーの場合

Dockerfileで非rootユーザー（appuser）を使用しているため、ファイルの所有権に注意してください。

## セキュリティ

- `.env`ファイルは絶対にGitにコミットしないでください
- 本番環境では必ず`SECRET_KEY`を変更してください
- 非rootユーザーでコンテナを実行しています

## ライセンス

[ライセンスを指定してください]

## 貢献

プルリクエストを歓迎します。大きな変更の場合は、まずissueを作成して変更内容を議論してください。