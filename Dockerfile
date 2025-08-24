FROM python:3.11-slim

# システムパッケージの更新とインストール
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    vim \
    && rm -rf /var/lib/apt/lists/*

# 非rootユーザーの作成
RUN useradd -m -u 1000 -s /bin/bash appuser

# ワーキングディレクトリの作成と権限設定
WORKDIR /app
RUN chown -R appuser:appuser /app

# 依存関係ファイルのコピー
COPY --chown=appuser:appuser requirements.txt .

# Pythonパッケージのインストール
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ユーザーの切り替え
USER appuser

# アプリケーションコードのコピー
COPY --chown=appuser:appuser . .

# 環境変数の設定
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="${PATH}:/home/appuser/.local/bin"

# ポートの公開
EXPOSE 8000 8888

# デフォルトコマンド
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]