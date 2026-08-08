import os
import logging
from dotenv import load_dotenv
from telegram.ext import Application, MessageHandler, filters
import unicodedata
from datetime import datetime, timezone
from db import connect

# Reads .env and makes BOT_TOKEN available to os.getenv
load_dotenv()

# Prints what the library is doing, so silence has a visible cause
logging.basicConfig(level=logging.INFO)

MY_USER_ID = 1858322772

async def on_business_message(update, context):
    msg = update.business_message

    if msg.from_user.id != MY_USER_ID:
        return
    if not msg.text:
        return

    text = unicodedata.normalize("NFC", msg.text)

    with connect() as c:
        products = c.execute(
            "SELECT id, name, match_phrase, profit, currency FROM products"
        ).fetchall()

        for p in products:
            if p["match_phrase"] not in text:
                continue

            try:
                c.execute(
                    "INSERT INTO sales (chat_id, message_id, customer, product_id,"
                    " profit, currency, sold_at) VALUES (?,?,?,?,?,?,?)",
                    (msg.chat.id, msg.message_id, msg.chat.username,
                     p["id"], p["profit"], p["currency"],
                     msg.date.astimezone(timezone.utc).isoformat()),
                )
                print(f"SALE: {p['name']} — {p['profit']} {p['currency']}")
            except Exception as e:
                print(f"Already recorded, skipping ({e})")
            break

def main():
    app = Application.builder().token(os.getenv("BOT_TOKEN")).build()

    # Only messages arriving through a Secretary connection
    app.add_handler(MessageHandler(filters.UpdateType.BUSINESS_MESSAGE, on_business_message))

    # Business updates are NOT sent unless listed here explicitly
    app.run_polling(allowed_updates=["business_connection", "business_message"])

if __name__ == "__main__":
    main()
