import os
import time
import asyncio
import requests
import logging
from dotenv import load_dotenv
from telegram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
BIRDEYE_KEY = os.getenv("BIRDEYE_API_KEY")

HEADERS = {
    "X-API-KEY": BIRDEYE_KEY,
    "x-chain": "solana"
}

seen_tokens = set()
logging.basicConfig(level=logging.INFO)


def get_trending_tokens():
    url = "https://public-api.birdeye.so/defi/token_trending"
    params = {"sort_by": "rank", "sort_type": "asc", "offset": 0, "limit": 20}
    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    return r.json().get("data", {}).get("tokens", [])


def get_token_price(address):
    url = "https://public-api.birdeye.so/defi/price"
    params = {"address": address}
    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    data = r.json().get("data", {})
    return {
        "price": data.get("value", 0),
        "change_24h": data.get("priceChange24h", 0)
    }


async def check_trending(bot: Bot):
    logging.info("Checking trending tokens...")
    try:
        tokens = get_trending_tokens()
    except Exception as e:
        logging.error(f"Failed to fetch trending: {e}")
        return

    new_entries = [t for t in tokens if t.get("address") not in seen_tokens]

    for token in new_entries:
        address = token.get("address")
        if not address:
            continue

        await asyncio.sleep(2)

        try:
            price_data = get_token_price(address)
        except Exception as e:
            logging.warning(f"Skipping {address}: {e}")
            seen_tokens.add(address)
            continue

        if abs(price_data["change_24h"]) < 5:
            seen_tokens.add(address)
            continue

        name = token.get("name", "Unknown")
        symbol = token.get("symbol", "???")
        rank = token.get("rank", "?")
        price = price_data["price"]
        change = price_data["change_24h"]
        change_emoji = "🟢" if change >= 0 else "🔴"
        change_str = f"+{change:.1f}%" if change >= 0 else f"{change:.1f}%"

        message = (
            f"🚨 *Trending Alert — #{rank}*\n\n"
            f"*{name}* (${symbol})\n"
            f"💰 Price: `${price:.8f}`\n"
            f"{change_emoji} 24h Change: `{change_str}`\n"
            f"🔗 [View on Birdeye](https://birdeye.so/token/{address}?chain=solana)"
        )

        await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="Markdown")
        logging.info(f"Alerted on {symbol}")
        seen_tokens.add(address)


async def main():
    bot = Bot(token=TELEGRAM_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text="🤖 Birdeye Alert Bot is live! Monitoring trending tokens...")
    logging.info("🤖 Bot started. Polling every 10 minutes.")

    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_trending, "interval", minutes=10, args=[bot])
    scheduler.start()

    await check_trending(bot)

    # Keep running forever
    while True:
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())