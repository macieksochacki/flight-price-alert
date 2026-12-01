import html
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def format_message(alert):
    # the price is a clickable link; & in the URL has to be escaped for Telegram HTML
    url = html.escape(f"https://www.aviasales.com{alert['link']}")
    return (
        f"{alert['origin']} to {alert['destination']}: "
        f'<a href="{url}">{alert["price"]} PLN</a>, '
        f"{alert['departure_at'][:10]} to {alert['return_at'][:10]}"
    )


def send_telegram(text):
    # no token when running locally, so just print instead of sending
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"No Telegram token, message:\n{text}")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true",
    }
    response = requests.post(url, data=data, timeout=10)
    response.raise_for_status()
