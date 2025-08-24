.PHONY: help build up down restart shell jupyter logs clean test lint format

# デフォルトターゲット
help:
	@echo "利用可能なコマンド:"
	@echo "  make build      - Dockerイメージをビルド"
	@echo "  make up         - コンテナを起動"
	@echo "  make down       - コンテナを停止・削除"
	@echo "  make restart    - コンテナを再起動"
	@echo "  make shell      - コンテナ内でbashシェルを実行"
	@echo "  make jupyter    - Jupyter Labを起動"
	@echo "  make logs       - コンテナのログを表示"
	@echo "  make clean      - 不要なファイルを削除"
	@echo "  make test       - テストを実行"
	@echo "  make lint       - コードのリントを実行"
	@echo "  make format     - コードをフォーマット"

# Dockerイメージのビルド
build:
	docker-compose build

# コンテナの起動
up:
	docker-compose up -d
	@echo "アプリケーション: http://localhost:8000"
	@echo "Jupyter Lab: http://localhost:8888"

# コンテナの停止・削除
down:
	docker-compose down

# コンテナの再起動
restart: down up

# コンテナ内でシェルを実行
shell:
	docker-compose exec app bash

# Jupyter Labの起動
jupyter:
	docker-compose exec app jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root

# ログの表示
logs:
	docker-compose logs -f

# 不要なファイルの削除
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name "*.egg" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ipynb_checkpoints" -exec rm -rf {} +

# テストの実行
test:
	docker-compose exec app pytest

# テストの実行（カバレッジ付き）
test-cov:
	docker-compose exec app pytest --cov=app --cov-report=html

# リントの実行
lint:
	docker-compose exec app flake8 app/
	docker-compose exec app mypy app/

# コードのフォーマット
format:
	docker-compose exec app black app/
	docker-compose exec app isort app/

# 開発用セットアップ（初回のみ）
setup: build
	cp .env.example .env
	@echo ".envファイルが作成されました。必要に応じて編集してください。"

# データベースマイグレーション
migrate:
	docker-compose exec app alembic upgrade head

# 新しいマイグレーションの作成
migration:
	docker-compose exec app alembic revision --autogenerate -m "$(MESSAGE)"

# GitHub MCP関連コマンド
test-github:
	python scripts/test_github.py

test-github-docker:
	docker-compose exec app python scripts/test_github.py

install-mcp:
	npm install

test-mcp-node:
	npm run test-mcp