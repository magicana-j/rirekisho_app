"""
ローカル開発サーバー
    python server.py
でブラウザで http://localhost:5000 にアクセス
"""

from flask import Flask, request, jsonify, send_from_directory, Response
from generate_pdf import generate_resume_pdf
import os

app = Flask(__name__, static_folder='.', static_url_path='')

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json(force=True)
        pdf_bytes = generate_resume_pdf(data)
        return Response(
            pdf_bytes,
            mimetype='application/pdf',
            headers={
                'Content-Disposition': 'attachment; filename*=UTF-8\'\'%E5%B1%A5%E6%AD%B4%E6%9B%B8.pdf',
                'Content-Length': str(len(pdf_bytes)),
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f'\n  履歴書作成アプリ起動中')
    print(f'  ブラウザで開く → http://localhost:{port}\n')
    app.run(host='127.0.0.1', port=port, debug=False)
