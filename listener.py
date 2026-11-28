import os
import logging
from dotenv import load_dotenv
from telegram.ext import Application, MessageHandler, filters
import unicodedata
from datetime import datetime, timezone
from db import connect

# Reads .env and makes BOT_TOKEN available to os.getenv
load_dotenv()


class RedactingFormatter(logging.Formatter):
    """Strips the bot token out of anything on its way to the console.

    The token reaches the logs by more than one route: httpx logs request URLs
    and Telegram carries the token in the URL path, while python-telegram-bot
    logs tracebacks whose InvalidToken message quotes the token verbatim.
    Redacting the formatted record catches every route at once.
    """

    def __init__(self, secret, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._secret = secret

    def format(self, record):
        message = super().format(record)
        if self._secret:
            message = message.replace(self._secret, "<BOT_TOKEN>")
        return message


# Prints what the library is doing, so silence has a visible cause
logging.basicConfig(level=logging.INFO)

for _handler in logging.getLogger().handlers:
    _handler.setFormatter(RedactingFormatter(os.getenv("BOT_TOKEN"), logging.BASIC_FORMAT))



async def on_business_message(update, context):
    msg = update.business_message
    
    if not msg.text:
        return

    text = unicodedata.normalize("NFC", msg.text)

    with connect() as c:
        # Is the sender one of my accounts? If not, it's a customer message.
        account = c.execute(
            "SELECT id, label FROM accounts WHERE user_id = ?",
            (msg.from_user.id,)
        ).fetchone()
        if account is None:
            return

        # Only phrases belonging to this account
        matches = c.execute("""
            SELECT ph.phrase, p.id AS product_id, p.name, p.profit, p.currency
            FROM phrases ph JOIN products p ON p.id = ph.product_id
            WHERE ph.account_id = ?
        """, (account["id"],)).fetchall()

        for m in matches:
            if m["phrase"] not in text:
                continue
            try:
                c.execute(
                    "INSERT INTO sales (chat_id, message_id, account_id, customer,"
                    " product_id, profit, currency, sold_at)"
                    " VALUES (?,?,?,?,?,?,?,?)",
                    (msg.chat.id, msg.message_id, account["id"], msg.chat.username,
                     m["product_id"], m["profit"], m["currency"],
                     msg.date.astimezone(timezone.utc).isoformat()),
                )
                print(f"SALE [{account['label']}]: {m['name']} — {m['profit']} {m['currency']}")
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
