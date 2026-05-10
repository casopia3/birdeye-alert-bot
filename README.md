# 🚨 Birdeye Trending Token Alert Bot

A real-time Telegram bot that monitors trending Solana tokens 
using the Birdeye Data API and sends alerts when tokens break out.

## Features
- Monitors top 20 trending tokens every 10 minutes
- Filters by price momentum (>5% 24h change)
- Real-time Telegram alerts with direct Birdeye links
- Built with Python + python-telegram-bot v22 (async)

## Birdeye Endpoints Used
- `/defi/token_trending` — fetch trending tokens
- `/defi/price` — get live price and 24h change

## Setup
1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Create `.env` with your keys:
   - TELEGRAM_TOKEN=your_token
   - TELEGRAM_CHAT_ID=your_chat_id
   - BIRDEYE_API_KEY=your_key
4. Run: `py bot.py`

## Built for
Birdeye Data 4-Week BIP Competition — Sprint 4 (May 2026)