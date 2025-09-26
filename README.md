# Python DevSecOps Demo

このプロジェクトは、GitHub Actionsを使用してCI/CDパイプラインにセキュリティテストを組み込むDevSecOpsの実践例です。

## 🎯 プロジェクトの目的

- **DevSecOpsの実装**: セキュリティを開発プロセス全体に統合
- **多層防御**: 複数のセキュリティツールによる包括的なチェック
- **自動化**: 手動セキュリティチェックの工数削減
- **早期発見**: 開発段階での脆弱性検出

## 🏗️ アーキテクチャ概要

```
開発者 → GitHub Push → GitHub Actions
                        ├─ SAST (CodeQL, Semgrep)
                        ├─ 依存関係チェック (Safety, pip-audit)
                        ├─ DAST (OWASP ZAP)
                        ├─ コンテナスキャン (Trivy)
                        └─ セキュリティゲート → デプロイ判定
```

## 📁 プロジェクト構成

```
python-devsecops-demo/
├── app.py                      # 脆弱性を含むサンプルFlaskアプリ
├── requirements.txt            # 本番用Python依存関係
├── requirements-dev.txt        # 開発・セキュリティツール依存関係
├── Dockerfile                  # セキュアなコンテナ設定
├── .gitignore                  # Git無視ファイル設定
├── README.md                   # このファイル
├── .github/
│   ├── workflows/
│   │   └── security.yml        # セキュリティパイプライン
│   └── dependabot.yml          # 依存関係自動更新
├── .semgrep/
│   └── rules.yml              # カスタムセキュリティルール
└── .zap/
    └── rules.tsv              # OWASP ZAP設定
```

## 🛡️ セキュリティチェック項目

### 1. SAST（静的アプリケーションセキュリティテスト）

#### CodeQL
- **目的**: GitHub純正の静的解析ツール
- **検出内容**: SQLインジェクション、XSS、ハードコード認証情報など
- **実行タイミング**: 全コミット

#### Semgrep
- **目的**: カスタムルールによる詳細チェック
- **検出内容**: プロジェクト固有の脆弱性パターン
- **設定ファイル**: `.semgrep/rules.yml`

### 2. 依存関係セキュリティ

#### Safety & pip-audit
- **目的**: Python依存関係の既知脆弱性チェック
- **データベース**: PyUp.io、OSV
- **アクション**: 脆弱性発見時のアラート

#### Dependabot
- **目的**: 依存関係の自動更新
- **頻度**: 毎日9:00（JST）
- **対象**: 全依存関係

### 3. DAST（動的アプリケーションセキュリティテスト）

#### OWASP ZAP
- **目的**: 実行中アプリケーションのセキュリティテスト
- **テスト対象**: HTTP/HTTPSエンドポイント
- **設定**: `.zap/rules.tsv`

### 4. コンテナセキュリティ

#### Trivy
- **目的**: コンテナイメージの脆弱性スキャン
- **対象**: OS、ライブラリ、アプリケーション依存関係
- **重要度**: CRITICAL、HIGH

#### Hadolint
- **目的**: Dockerfileのベストプラクティスチェック
- **チェック内容**: セキュリティ、効率性、保守性

## 🚀 使用方法

### 1. ローカル開発

```bash
# リポジトリのクローン
git clone https://github.com/your-username/python-devsecops-demo.git
cd python-devsecops-demo

# 仮想環境の作成
python -m venv venv

# 仮想環境の有効化
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 依存関係のインストール
pip install --upgrade pip
pip install -r requirements.txt

# アプリケーションの起動（デフォルトポート8000）
python app.py

# カスタムポートで起動する場合
# PORT=9000 python app.py

# ヘルスチェック
curl http://localhost:8000/health

# 仮想環境の無効化（作業終了時）
deactivate
```

### 2. Docker実行

```bash
# イメージのビルド
docker build -t python-devsecops-demo .

# コンテナの実行
docker run -p 8000:8000 python-devsecops-demo

# ヘルスチェック
curl http://localhost:8000/health
```

### 3. セキュリティテストの実行

```bash
# 仮想環境が有効化されていることを確認
source venv/bin/activate

# 開発用依存関係のインストール（セキュリティツール含む）
pip install -r requirements-dev.txt

# 依存関係チェック
safety check
pip-audit

# Semgrepスキャン
semgrep --config=.semgrep/rules.yml .

# コード品質チェック
black --check .
flake8 .
isort --check-only .

# Trivyスキャン（別途システムインストール必要）
# macOS: brew install trivy
# Ubuntu: apt-get install trivy
trivy image python-devsecops-demo:latest
```

## ⚠️ 含まれている脆弱性

このサンプルアプリには、学習目的で以下の脆弱性が含まれています：

### 1. SQLインジェクション (CWE-89)
```python
# app.py:14
query = f"SELECT * FROM users WHERE id = {user_id}"
```

### 2. XSS (CWE-79)
```python
# app.py:29
return f"<p>コメント: {comment}</p>"
```

### 3. ハードコード認証情報 (CWE-798)
```python
# app.py:32
API_KEY = "sk-1234567890abcdef"
```

### 4. ディレクトリトラバーサル (CWE-22)
```python
# app.py:38
with open(filename, 'r') as f:
```

## 🔧 修正例

### SQLインジェクション修正
```python
# 修正前
query = f"SELECT * FROM users WHERE id = {user_id}"

# 修正後
query = "SELECT * FROM users WHERE id = ?"
cursor.execute(query, (user_id,))
```

### XSS修正
```python
# 修正前
return f"<p>コメント: {comment}</p>"

# 修正後
from markupsafe import escape
return f"<p>コメント: {escape(comment)}</p>"
```

## 📊 セキュリティメトリクス

GitHub Actionsの実行により、以下のメトリクスが収集されます：

- **検出脆弱性数**: 各ツールでの発見数
- **修正時間**: 脆弱性発見から修正まで
- **パイプライン実行時間**: セキュリティチェック全体の所要時間
- **成功率**: セキュリティゲート通過率

## 🔄 CI/CD フロー

1. **コード変更** → GitHub Push
2. **ビルド&テスト** → 基本動作確認
3. **並列セキュリティスキャン**:
   - CodeQL静的解析
   - Semgrepカスタムルール
   - 依存関係チェック
   - DAST（ZAP）
   - コンテナスキャン
4. **セキュリティゲート** → 結果評価
5. **デプロイ判定** → 成功時のみデプロイ許可

## 🎛️ カスタマイズ

### セキュリティルールの追加

`.semgrep/rules.yml`にプロジェクト固有のルールを追加：

```yaml
- id: custom-rule
  pattern: dangerous_function(...)
  message: "危険な関数の使用が検出されました"
  languages: [python]
  severity: ERROR
```

### ZAP設定の調整

`.zap/rules.tsv`で誤検知の調整：

```tsv
# 新しいルールID  アクション  説明
12345           IGNORE      プロジェクト固有の誤検知
```

## 🚨 トラブルシューティング

### よくある問題

#### 1. CodeQL分析失敗
```
Error: Could not detect the dominant language
```
**解決**: `matrix.language`の設定確認

#### 2. ZAPタイムアウト
```
Error: Connection timeout
```
**解決**: アプリ起動待機時間の延長

#### 3. 依存関係脆弱性
```
found 5 high severity vulnerabilities
```
**解決**: `pip install --upgrade package-name`

## 📚 参考リンク

- [GitHub Advanced Security](https://docs.github.com/ja/code-security)
- [OWASP DevSecOps Guideline](https://owasp.org/www-project-devsecops-guideline/)
- [Semgrep Rules](https://semgrep.dev/explore)
- [OWASP ZAP Documentation](https://www.zaproxy.org/docs/)
- [Trivy Documentation](https://trivy.dev/)

## 📄 ライセンス

MIT License

## 🤝 コントリビューション

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

**⚠️ 注意**: このプロジェクトは教育目的で作成されており、意図的に脆弱性を含んでいます。本番環境では使用しないでください。