# 履歴書作成アプリ（厚生労働省推奨様式）

## 必要環境

- Python 3.9 以上

## セットアップ（初回のみ）

```bash
pip install -r requirements.txt
```

## 起動

```bash
python server.py
```

ターミナルに表示された URL（http://localhost:5000）をブラウザで開く。

## 使い方

1. フォームに必要事項を入力する
2. 右側の「証明写真」エリアをクリックして写真ファイルを選択（JPG/PNG）
3. 「PDF を生成する」ボタンをクリックすると `履歴書.pdf` がダウンロードされる

## ファイル構成

```
resume_app/
├── index.html        ← 入力フォーム（ブラウザで表示）
├── generate_pdf.py   ← PDF生成ロジック（reportlab）
├── server.py         ← ローカルサーバー（Flask）
├── requirements.txt  ← 依存パッケージ
└── README.md
```

## 注意

- 生成した PDF はすべてローカルで処理されます。データがサーバーに送信されることはありません。
- 証明写真は縦4cm×横3cmの上半身正面・無帽写真を推奨します。
