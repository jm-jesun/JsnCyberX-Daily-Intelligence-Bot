import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
from .collector import collect
from .summarizer import summarize
from .telegram import send_message

def build_briefing(now=None):
    now = now or datetime.now(ZoneInfo("Asia/Dhaka"))
    period = "morning" if now.hour < 15 else "night"
    label = "সকালের briefing" if period == "morning" else "রাতের briefing"
    news = collect(period=period)
    lines = ["🧠 JsnCyberX | Daily Intelligence",
        f"📅 {now.strftime('%d %B %Y')} • {now.strftime('%I:%M %p')} (বাংলাদেশ সময়)",
        f"📌 {label}", ""]
    if period == "night":
        lines.append("আজ বাংলাদেশে যা যা ঘটল, তার সঙ্গে বাংলাদেশের cybersecurity ও AI আপডেট:")
    else:
        lines.append("বাংলাদেশের cybersecurity ও AI আপডেট, সঙ্গে বিশ্বের গুরুত্বপূর্ণ খবর:")
    total = 0
    for category, stories in news.items():
        lines.extend(["", f"━━━━ {category} ━━━━"])
        lines.append(summarize(stories))
        total += len(stories)
    lines.extend(["", "🔎 চাকরি/ইভেন্ট/বাউন্টির deadline ও শর্ত মূল লিংকে যাচাই করুন।",
                  "— JsnCyberX Intelligence Bot"])
    if total == 0:
        lines.insert(4, "এই সময়ে ফিডে নতুন story পাওয়া যায়নি।")
    return "\n".join(lines), total

def main():
    parser = argparse.ArgumentParser(description="JsnCyberX Daily Intelligence Bot")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the briefing instead of sending it to Telegram (no token needed).")
    args = parser.parse_args()
    text, total = build_briefing()
    if args.dry_run:
        print(text)
        print(f"\n[dry-run] Stories collected: {total}. Nothing was sent.")
        return
    send_message(text)
    print(f"Sent briefing. Stories collected: {total}")

if __name__ == "__main__":
    main()
