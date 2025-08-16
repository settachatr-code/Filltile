from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from openpyxl import load_workbook, Workbook
import datetime
import re
import os

app = Flask(__name__)

# LINE credentials (replace with your actual credentials)
line_bot_api = LineBotApi('Htr+xcS69uOdiUvaRXQ0VLFAwazF18vAUDavIobPVfP14msx1b3pqOJfPFLORUMPJaAt4CjwXDsgu1Q7ygMmVdAqL+ZOHxGwQMRzCaBzFlEIdZ6Z9O+AE08nkZipNh8xMkaib0lYi1lh2n+aZgqSpQdB04t89/1O/w1cDnyilFU=')
handler = WebhookHandler('d6a6c9d10bbcc6e1bf52cb5c16ee1ad7')

# Excel file path
excel_path = Tiling_Progress_Tracker.xlsx

def parse_message(message):
    # Example format: "Room601 Kitchen 16/8/2025 8Person 60%"
    pattern = r"Room(\d+)\s+(\w+)\s+(\d{1,2}/\d{1,2}/\d{4})\s+(\d+)Person\s+(\d+)%"
    match = re.match(pattern, message)
    if match:
        room, area, date, workers, progress = match.groups()
        return [room, area, date, workers, progress]
    return None

def save_to_excel(data):
    try:
        wb = load_workbook(excel_path)
        ws = wb.active
    except FileNotFoundError:
        wb = Workbook()
        ws = wb.active
        ws.append(['Timestamp', 'Room', 'Area', 'Date', 'Workers', 'Progress'])

    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ws.append([timestamp] + data)
    wb.save(excel_path)

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)

    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_message = event.message.text
    parsed_data = parse_message(user_message)

    if parsed_data:
        save_to_excel(parsed_data)
        reply_text = "Message saved to Excel!"
    else:
        reply_text = "Invalid message format. Please use: Room601 Kitchen 16/8/2025 8Person 60%"

    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
