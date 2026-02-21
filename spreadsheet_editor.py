"""Google Sheets API を使ったスプレッドシート編集ツール"""

import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"


def get_service():
    """認証してSheetsサービスを返す"""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"エラー: {CREDENTIALS_FILE} が見つかりません。")
                print("Google Cloud Console から OAuth 2.0 クライアントIDの認証情報をダウンロードしてください。")
                print("https://console.cloud.google.com/apis/credentials")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return build("sheets", "v4", credentials=creds)


def read_sheet(spreadsheet_id, range_name):
    """スプレッドシートのデータを読み取る"""
    service = get_service()
    if not service:
        return None
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=range_name,
    ).execute()
    values = result.get("values", [])
    if not values:
        print("データが見つかりません。")
        return []
    for row in values:
        print("\t".join(str(cell) for cell in row))
    return values


def write_sheet(spreadsheet_id, range_name, values):
    """スプレッドシートにデータを書き込む"""
    service = get_service()
    if not service:
        return None
    body = {"values": values}
    result = service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption="USER_ENTERED",
        body=body,
    ).execute()
    print(f"{result.get('updatedCells')} セルを更新しました。")
    return result


def append_sheet(spreadsheet_id, range_name, values):
    """スプレッドシートにデータを追記する"""
    service = get_service()
    if not service:
        return None
    body = {"values": values}
    result = service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption="USER_ENTERED",
        body=body,
    ).execute()
    print(f"{result.get('updates', {}).get('updatedCells', 0)} セルを追記しました。")
    return result


def clear_sheet(spreadsheet_id, range_name):
    """スプレッドシートの範囲をクリアする"""
    service = get_service()
    if not service:
        return None
    result = service.spreadsheets().values().clear(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        body={},
    ).execute()
    print(f"範囲 {result.get('clearedRange')} をクリアしました。")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Google Sheets 編集ツール")
    parser.add_argument("action", choices=["read", "write", "append", "clear"],
                        help="実行するアクション")
    parser.add_argument("spreadsheet_id", help="スプレッドシートID")
    parser.add_argument("range", help="セル範囲 (例: Sheet1!A1:C3)")
    parser.add_argument("--data", help="書き込むデータ (JSON形式, 例: '[[\"A\",\"B\"],[\"1\",\"2\"]]')")

    args = parser.parse_args()

    if args.action == "read":
        read_sheet(args.spreadsheet_id, args.range)
    elif args.action == "write":
        if not args.data:
            print("エラー: --data が必要です。")
        else:
            write_sheet(args.spreadsheet_id, args.range, json.loads(args.data))
    elif args.action == "append":
        if not args.data:
            print("エラー: --data が必要です。")
        else:
            append_sheet(args.spreadsheet_id, args.range, json.loads(args.data))
    elif args.action == "clear":
        clear_sheet(args.spreadsheet_id, args.range)
