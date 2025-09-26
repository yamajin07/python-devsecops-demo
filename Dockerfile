# セキュアなPython Flask アプリケーション用Dockerfile
FROM python:3.11-slim

# セキュリティベストプラクティス: 非rootユーザーの作成
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 作業ディレクトリの設定
WORKDIR /app

# セキュリティ更新の適用
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# 依存関係を先にコピー（Dockerレイヤーキャッシュ最適化）
COPY requirements.txt .

# 依存関係のインストール
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# アプリケーションコードをコピー
COPY app.py .

# ファイルの所有者を変更
RUN chown -R appuser:appuser /app

# 非rootユーザーに切り替え
USER appuser

# ポートを公開
EXPOSE 8000

# ヘルスチェック用エンドポイントを追加
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# アプリケーション起動
CMD ["python", "app.py"]
