import html, json, re, time
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, urlunsplit
import feedparser
from .config import ROOT, LOOKBACK_HOURS, MAX_STORIES_PER_CATEGORY

TRACKING = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content","fbclid","gclid"}

def clean_url(url):
    try:
        p = urlsplit((url or "").strip())
        q = "&".join(x for x in p.query.split("&") if x and x.split("=")[0].lower() not in TRACKING)
        return urlunsplit((p.scheme, p.netloc, p.path.rstrip("/"), q, ""))
    except Exception:
        return (url or "").strip()

def plain(value):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()

def title_key(title):
    """Normalised title for de-duplicating the same story from several feeds."""
    t = re.sub(r"\s+-\s+[^-]{2,60}$", "", plain(title).lower())
    return re.sub(r"[^a-z0-9\u0980-\u09ff]+", " ", t).strip()

def published(entry, lookback_hours):
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        return datetime.fromtimestamp(time.mktime(parsed), tz=timezone.utc)
    return datetime.now(timezone.utc) - timedelta(hours=lookback_hours)

def _normalise(config):
    """Accept both the new {when, max_stories, lookback_hours, sources} shape
    and the old plain list-of-sources shape."""
    if isinstance(config, list):
        return {"when": "both", "max_stories": MAX_STORIES_PER_CATEGORY,
                "lookback_hours": LOOKBACK_HOURS, "sources": config, "must_match": []}
    return {
        "when": config.get("when", "both"),
        "max_stories": int(config.get("max_stories", MAX_STORIES_PER_CATEGORY)),
        "lookback_hours": int(config.get("lookback_hours", LOOKBACK_HOURS)),
        "sources": config.get("sources", []),
        "must_match": config.get("must_match", []),
    }

def collect(period="both", feeds=None, now=None):
    """Collect stories for a briefing.

    period: "morning" or "night". Categories whose "when" is "night"
    (e.g. the day's Bangladesh news) are skipped in the morning briefing,
    and vice versa. "both" categories appear in every briefing.
    """
    if feeds is None:
        feeds = json.loads((ROOT / "config" / "feeds.json").read_text(encoding="utf-8"))
    now = now or datetime.now(timezone.utc)
    result, seen_urls, seen_titles = {}, set(), set()
    for category, raw_config in feeds.items():
        cfg = _normalise(raw_config)
        if cfg["when"] not in ("both", period):
            continue
        cutoff = now - timedelta(hours=cfg["lookback_hours"])
        stories, local_urls, local_titles = [], set(), set()
        for source_index, source in enumerate(cfg["sources"]):
            try:
                parsed = feedparser.parse(source["url"])
                for e in parsed.entries:
                    link, title = clean_url(e.get("link", "")), plain(e.get("title", ""))
                    key = title_key(title)
                    if not link or not title or link in seen_urls or link in local_urls or (key and (key in seen_titles or key in local_titles)):
                        continue
                    dt = published(e, cfg["lookback_hours"])
                    if dt < cutoff:
                        continue
                    summary_text = plain(e.get('summary', e.get('description', '')))
                    # Google News summaries repeat "title + outlet"; the outlet
                    # name alone (e.g. "United News of Bangladesh") must not
                    # make a global story count as a Bangladesh story.
                    core = title.rsplit(" - ", 1)[0]
                    if summary_text.lower().startswith(core.lower()):
                        summary_text = summary_text[len(core):]
                        if len(summary_text) < 80:  # just the outlet name
                            summary_text = "" 
                    haystack = f"{core} {summary_text}".lower()  # core = title without outlet suffix
                    if any(not any(term.lower() in haystack for term in group)
                           for group in source.get("must_match", cfg["must_match"])):
                        continue  # e.g. a global cyber story with no Bangladesh link
                    local_urls.add(link)
                    if key:
                        local_titles.add(key)
                    stories.append({
                        "category": category, "source": source["name"], "title": title[:300],
                        "summary": plain(e.get("summary", e.get("description", "")))[:1200],
                        "url": link, "published": dt.isoformat(), "_source_index": source_index,
                    })
            except Exception as exc:
                print(f"[WARN] {source.get('name')} feed failed: {exc}")
        stories.sort(key=lambda x: x["published"], reverse=True)
        # Round-robin across sources so one busy source (e.g. general cyber
        # news) cannot crowd out jobs/events/bounty sources entirely.
        by_source = {}
        for story in stories:
            by_source.setdefault(story.pop("_source_index"), []).append(story)
        selected = []
        while len(selected) < cfg["max_stories"] and any(by_source.values()):
            for queue in by_source.values():
                if queue and len(selected) < cfg["max_stories"]:
                    selected.append(queue.pop(0))
        selected.sort(key=lambda x: x["published"], reverse=True)
        # Only stories actually shown block the same story in a later
        # category; unshown candidates stay available there.
        for story in selected:
            seen_urls.add(story["url"])
            k = title_key(story["title"])
            if k:
                seen_titles.add(k)
        result[category] = selected
    return result
