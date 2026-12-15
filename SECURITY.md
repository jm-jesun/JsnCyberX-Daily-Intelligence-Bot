# Security Policy

## Secrets
Never commit `.env`, bot tokens, chat IDs or API keys. Store them in GitHub
Actions Secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GEMINI_API_KEY`).
If a token is ever exposed, revoke it immediately through @BotFather.

## Reporting
Found a security issue in this project? Please open a GitHub issue without
including any secret values, or contact the repository owner privately.

## Data sources
The bot only reads public RSS feeds and public, indexed job/event pages.
It does not log in to or scrape LinkedIn or any other service.
