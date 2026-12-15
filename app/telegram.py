import requests
from .config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_message(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID.")
    endpoint = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    chunks, remaining = [], text
    while remaining:
        if len(remaining) <= 3900:
            chunks.append(remaining); break
        i = remaining.rfind("\n", 0, 3900)
        if i < 1000: i = 3900
        chunks.append(remaining[:i]); remaining = remaining[i:].lstrip()
    for chunk in chunks:
        r = requests.post(endpoint, json={"chat_id":TELEGRAM_CHAT_ID,"text":chunk,
            "disable_web_page_preview":True}, timeout=30)
        r.raise_for_status()
        if not r.json().get("ok"):
            raise RuntimeError(f"Telegram API error: {r.text}")
