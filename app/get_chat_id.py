import requests
from .config import TELEGRAM_BOT_TOKEN
if not TELEGRAM_BOT_TOKEN:
    raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env first.")
data = requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates", timeout=20).json()
if not data.get("ok"):
    raise SystemExit(data)
for u in data.get("result", []):
    m = u.get("message") or u.get("edited_message")
    if m:
        c = m.get("chat", {})
        print("Chat ID:", c.get("id"), "| type:", c.get("type"))
