# Spreadsheet Editor

Google Sheets API を使ったスプレッドシート編集ツール。

## セットアップ

1. 依存パッケージをインストール:
```bash
pip install -r requirements.txt
```

2. Google Cloud Console で OAuth 2.0 認証情報を作成し、`credentials.json` として保存:
   - https://console.cloud.google.com/apis/credentials
   - Google Sheets API を有効化
   - OAuth 2.0 クライアントIDを作成 → JSONをダウンロード

## 使い方

```bash
# 読み取り
python spreadsheet_editor.py read <SPREADSHEET_ID> "Sheet1!A1:C10"

# 書き込み
python spreadsheet_editor.py write <SPREADSHEET_ID> "Sheet1!A1:B2" --data '[["名前","年齢"],["太郎","25"]]'

# 追記
python spreadsheet_editor.py append <SPREADSHEET_ID> "Sheet1!A1" --data '[["花子","30"]]'

# クリア
python spreadsheet_editor.py clear <SPREADSHEET_ID> "Sheet1!A1:C10"
```

`SPREADSHEET_ID` はスプレッドシートURLの `https://docs.google.com/spreadsheets/d/<ここ>/edit` の部分です。
