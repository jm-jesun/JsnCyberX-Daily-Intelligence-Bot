import requests
from .config import GEMINI_API_KEY, GEMINI_MODEL

PROMPT = """আপনি একজন নিরপেক্ষ বাংলা সংবাদ সম্পাদক। সহজ বাংলায় সংক্ষিপ্ত সারাংশ লিখুন।
তথ্য বানাবেন না। শিরোনাম, ২-৩ বাক্যের সারাংশ, কেন গুরুত্বপূর্ণ এবং মূল source link রাখুন।
CVE নম্বর থাকলে কেবল উৎসে থাকলেই উল্লেখ করুন। অনির্ভরযোগ্য দাবিকে নিশ্চিত তথ্য বলবেন না।
চাকরি, ইভেন্ট, CTF বা বাউন্টি হলে উৎসে থাকা deadline, তারিখ, জায়গা (physical/online) ও আবেদনের লিংক আলাদা করে দিন; উৎসে না থাকলে বানাবেন না।
কোনো AI প্রজেক্টকে "জনপ্রিয়" বা "সবচেয়ে আলোচিত" বলবেন কেবল উৎসে সেরকম প্রমাণ (award, ব্যবহারকারী সংখ্যা, একাধিক প্রতিবেদন) থাকলেই।
"""

def fallback(s):
    t = (s.get("summary") or "").strip()
    # Google News summaries often just repeat "title + outlet"; skip those.
    if not t or t.lower().startswith(s.get("title", "").lower()[:60]):
        return "বিস্তারিত মূল লিংকে পড়ুন।"
    return t[:417] + ("..." if len(t) > 420 else "")

def summarize(stories):
    if not stories:
        return "এই বিভাগে এই সময়ে নতুন নিশ্চিত আপডেট পাওয়া যায়নি।"
    if not GEMINI_API_KEY:
        return "\n".join(f"• {s['title']}\n  {fallback(s)}\n  সূত্র: {s['source']} — {s['url']}" for s in stories)
    items = "\n\n".join(
        f"বিভাগ: {s['category']}\nসূত্র: {s['source']}\nশিরোনাম: {s['title']}\n"
        f"বিবরণ: {s['summary']}\nপ্রকাশ: {s['published']}\nলিংক: {s['url']}" for s in stories
    )
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    try:
        r = requests.post(endpoint, params={"key": GEMINI_API_KEY},
            json={"system_instruction":{"parts":[{"text":PROMPT}]},
                  "contents":[{"parts":[{"text":items}]}],
                  "generationConfig":{"temperature":0.2,"maxOutputTokens":3000}}, timeout=45)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as exc:
        print(f"[WARN] Gemini unavailable; using fallback: {exc}")
        return "\n".join(f"• {s['title']}\n  {fallback(s)}\n  সূত্র: {s['source']} — {s['url']}" for s in stories)
