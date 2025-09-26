from flask import Flask, request, jsonify
import sqlite3
import os
from markupsafe import escape

app = Flask(__name__)

# ⚠️ 脆弱性1: SQLインジェクション
@app.route('/user/<int:user_id>')
def get_user(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    # 危険: パラメータを直接SQLクエリに埋め込み
    query = f"SELECT * FROM users WHERE id = {user_id}"
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        return jsonify(rows)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# ⚠️ 脆弱性2: XSS（クロスサイトスクリプティング）
@app.route('/comment', methods=['POST'])
def add_comment():
    comment = request.json.get('comment', '')  # サニタイズなし
    # HTMLに直接出力（危険）
    return f"<p>コメント: {comment}</p>"

# ⚠️ 脆弱性3: 機密情報のハードコーディング
API_KEY = "sk-1234567890abcdef"  # 本来は環境変数で管理すべき

# ⚠️ 脆弱性4: ディレクトリトラバーサル
@app.route('/file/<path:filename>')
def serve_file(filename):
    # 危険: パス検証なしでファイルアクセス
    with open(filename, 'r') as f:
        return f.read()

# ヘルスチェックエンドポイント（DAST用）
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Application is running'})

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=True)