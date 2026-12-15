import time, unittest
from datetime import datetime, timezone
from unittest.mock import patch
from app.collector import collect, title_key

NOW = datetime(2026, 12, 14, 15, 7, tzinfo=timezone.utc)  # 21:07 Dhaka

def entry(title, link, hours_ago=1):
    ts = NOW.timestamp() - hours_ago * 3600
    return {"title": title, "link": link, "summary": "s",
            "published_parsed": time.gmtime(ts)}

FEEDS = {
    "BD news": {"when": "night", "max_stories": 5, "lookback_hours": 24,
                "sources": [{"name": "A", "url": "https://example.com/a"}]},
    "BD cyber": {"when": "both", "max_stories": 2, "lookback_hours": 168,
                 "sources": [{"name": "B", "url": "https://example.com/b"}]},
}

class FakeParsed:
    def __init__(self, entries): self.entries = entries

def fake_parse(url):
    if url.endswith("/a"):
        return FakeParsed([entry("Dhaka news - Daily", "https://x/1"),
                           entry("Old news", "https://x/2", hours_ago=48)])
    return FakeParsed([entry("Cyber job in Dhaka", "https://x/3", hours_ago=72),
                       entry("Cyber job in Dhaka - LinkedIn", "https://x/4", hours_ago=70),
                       entry("CTF event", "https://x/5", hours_ago=2)])

class CollectTests(unittest.TestCase):
    def test_night_includes_bd_news_and_dedupes(self):
        with patch("app.collector.feedparser.parse", side_effect=fake_parse):
            out = collect(period="night", feeds=FEEDS, now=NOW)
        self.assertEqual([s["title"] for s in out["BD news"]], ["Dhaka news - Daily"])
        # 7-day lookback keeps the 3-day-old job; duplicate title dropped; cap = 2
        self.assertEqual(len(out["BD cyber"]), 2)

    def test_morning_skips_night_only_category(self):
        with patch("app.collector.feedparser.parse", side_effect=fake_parse):
            out = collect(period="morning", feeds=FEEDS, now=NOW)
        self.assertNotIn("BD news", out)
        self.assertIn("BD cyber", out)

    def test_title_key_strips_source_suffix(self):
        self.assertEqual(title_key("Cyber job - LinkedIn"), title_key("Cyber job"))

if __name__ == "__main__":
    unittest.main()
