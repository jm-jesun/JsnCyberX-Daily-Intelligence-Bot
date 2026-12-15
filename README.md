# JsnCyberX Daily Intelligence Bot

A free-first Telegram briefing bot with a Bangladesh focus: the day's
Bangladesh news at night, Bangladesh cybersecurity (work, jobs, physical
events, CTFs and bounties) and Bangladesh AI progress twice a day, plus
world, global AI/technology and global cybersecurity headlines.
Summaries are in Bangla (Gemini when configured, local fallback otherwise).

## Briefing categories

| Category | 09:07 briefing | 21:07 briefing | Lookback |
| --- | --- | --- | --- |
| 🇧🇩 বাংলাদেশ — আজকের খবর (what happened in Bangladesh today) | — | ✅ | 24 hours |
| 🛡️ বাংলাদেশ Cybersecurity — কাজ, চাকরি, ইভেন্ট ও বাউন্টি | ✅ | ✅ | 7 days |
| 🤖 বাংলাদেশ AI — অগ্রগতি ও জনপ্রিয় প্রজেক্ট | ✅ | ✅ | 7 days |
| 🌍 World | ✅ | ✅ | 30 hours |
| 🌐 Global AI & Technology | ✅ | ✅ | 30 hours |
| 🔐 Global Cybersecurity | ✅ | ✅ | 30 hours |

Jobs, events and bounties use a 7-day lookback so a deadline is not missed
just because the post is a few days old; the same item can therefore appear
in more than one briefing. Categories, sources, lookbacks and per-category
caps all live in `config/feeds.json` — edit that file, no code change needed.

## Sources and honest limits

- Bangladesh categories use Google News RSS search feeds over Bangladeshi
  outlets (Prothom Alo, The Daily Star, bdnews24, Dhaka Tribune, TBS) and
  public job/event pages (including public LinkedIn and Bdjobs pages that
  Google has indexed).
- This does **not** log in to or scrape LinkedIn. A job that only exists
  behind LinkedIn's login wall will not appear. Always verify a job, event
  or bounty — deadline, venue, eligibility — on the original link.
- "Popular / most talked about" AI projects are only described that way
  when a source gives evidence (an award, user numbers, several reports);
  the summariser is instructed not to invent it.

## Schedule
Configured for 09:07 and 21:07 Bangladesh time (Asia/Dhaka) via GitHub
Actions; your PC does not need to stay on. GitHub scheduled workflows may
be delayed during high load.

## Setup
1. In Telegram, message `@BotFather`, run `/newbot`, and save the token privately.
2. Open your new bot and press **Start**.
3. Create a local `.env` from `.env.example`, add the bot token, then run `python -m app.get_chat_id` to display your chat ID.
4. Optional: create a Gemini API key at https://aistudio.google.com/app/apikey. Free access and quotas may vary.
5. Create a GitHub repository and upload this project.
6. In GitHub: Settings → Secrets and variables → Actions → New repository secret. Add `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, and optionally `GEMINI_API_KEY`.
7. Optionally add repository variable `GEMINI_MODEL` = `gemini-2.5-flash`.
8. Ensure the workflow is on the default branch. Open Actions → Daily News Briefing → Run workflow to test.

## Local test (Python 3.11+)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Kali: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.main --dry-run   # prints the briefing, sends nothing, no token needed
python -m app.main             # sends it to Telegram
python -m unittest discover -s tests
```

## Security
Never commit `.env`, expose tokens, or paste secrets into chat. Use GitHub
Secrets. If a token is exposed, revoke it through BotFather. Verify critical
vulnerability, job and bounty claims against the original source.
