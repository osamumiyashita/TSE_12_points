以下のファイルを現在のディレクトリ（I:\マイドライブ\0000_claude_code\lss_ranking_list）に作成してください。

## 作成するファイル一覧

### 1. Dockerfile
Python 3.11-slim をベースとした開発環境用のDockerfile。非rootユーザーでの実行、必要なシステムパッケージとPythonパッケージのインストール、適切なワーキングディレクトリの設定を含む。

### 2. docker-compose.yml
開発用のDocker Compose設定ファイル。現在のディレクトリを `/app` にマウント、環境変数の設定、ポート8000（Web API用）と8888（Jupyter用）のフォワーディング設定を含む。

### 3. requirements.txt
以下のパッケージを含むPython依存関係ファイル：
- データ分析: pandas, numpy, matplotlib, seaborn, plotly
- Web開発: fastapi, uvicorn, flask
- 開発ツール: jupyter, jupyterlab, ipython
- データ取得: requests, beautifulsoup4, lxml
- テスト: pytest, pytest-cov
- その他: python-dotenv, pydantic

### 4. .dockerignore
Docker build時に除外するファイル・ディレクトリの設定（__pycache__, .git, .vscode, *.pyc, .env など）

### 5. .env.example
環境変数のサンプルファイル。DATABASE_URL, DEBUG, SECRET_KEY などの設定例を含む。

### 6. Makefile
よく使うDockerコマンドのショートカット：
- `make build`: Docker イメージのビルド
- `make up`: コンテナの起動
- `make down`: コンテナの停止
- `make shell`: コンテナ内でのシェル実行
- `make jupyter`: Jupyter Lab の起動
- `make logs`: ログの表示

### 7. README.md
プロジェクトの説明、セットアップ方法、使用方法を記載したドキュメント。

### 8. app/main.py
FastAPI を使用したサンプルWebアプリケーション。基本的なAPIエンドポイントとヘルスチェック機能を含む。

### 9. app/__init__.py
Pythonパッケージ用の空ファイル。

## 要件
- Python 3.11-slim ベースイメージ
- セキュリティを考慮した非rootユーザー実行
- 開発効率を重視したホットリロード対応
- Jupyterでのプロトタイピング環境
- データ分析とWeb開発の両方に対応
- 簡単なコマンドでの環境起動・停止

各ファイルの内容は実用的で本格的な開発に使えるレベルで作成してください。コメントも適切に含めて、保守しやすいコードにしてください。