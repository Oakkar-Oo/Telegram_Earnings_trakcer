# Telegram Sales Tracker

Records sales made through my personal Telegram accounts and shows the profit on a local dashboard.

I sell three products in Telegram DMs. When a sale is finished, I send one of a set of canned replies — one reply per product, and a different wording on each of my two accounts. Payment is already received by the time that reply goes out, so **every reply sent = one confirmed sale**. A bot watches for those replies and records them.

## How it works

```
Telegram (my accounts) → bot with Secretary Mode → listener.py → sales.db → app.py → browser
```

A bot with **Secretary Mode** enabled (formerly called Business Mode in BotFather; the Bot API field names are unchanged) is connected under *Settings → Telegram Business → Chatbots* on both selling accounts. It receives `business_message` updates for the chats it manages.

Two details that matter:

- `business_message` carries messages from **both** sides of a chat. The listener looks the sender ID up in the `accounts` table — if it isn't one of mine, it's a customer message and gets ignored.
- Business updates are **not** delivered unless `business_connection` and `business_message` are listed explicitly in `allowed_updates`. Without that the bot connects, reports no errors, and receives nothing.

The bot only reads. It never sends, replies, or deletes.

## Files

| File | Purpose |
|---|---|
| `db.py` | Schema and the `connect()` helper. Run once to create `sales.db`. |
| `listener.py` | Long-polling bot. Watches for my auto-replies and records sales. Must be running to catch sales. |
| `app.py` | Flask dashboard on `http://127.0.0.1:5000`. |
| `templates/index.html` | Dashboard markup. |
| `static/style.css` | Dashboard styling. |
| `.env` | `BOT_TOKEN=...` — never committed. |

## Database

```
accounts   id, user_id, label                    -- my selling accounts
products   id, name, profit, currency            -- what I sell, current profit
phrases    id, product_id, account_id, phrase    -- one phrase per product per account
sales      id, chat_id, message_id, account_id, customer,
           product_id, profit, currency, sold_at
```

Two deliberate choices:

**`profit` and `currency` are copied onto each sale row** at the moment of insert, rather than looked up from `products`. Changing a price later never rewrites past totals.

**`UNIQUE (chat_id, message_id)`** makes reprocessing safe. If Telegram replays an update after a restart, the insert is rejected instead of creating a duplicate sale. A message ID is only unique within one chat, so the pair is what's unique — neither column alone would work.

## Running it

```powershell
.venv\Scripts\Activate.ps1

python listener.py     # terminal 1 — must stay running
python app.py          # terminal 2 — dashboard
```

## Timezone

Customers are in Myanmar, so days are counted in Myanmar time (UTC+6:30, no daylight saving). Timestamps are stored in UTC and shifted at query time. **Both sides of any date comparison must get the same shift**, or sales land on the wrong day.

## Things that bit me

- **Don't name a file after a stdlib module.** An `inspect.py` in the project root shadowed the real `inspect` and broke Flask's import chain, with an error pointing deep inside Werkzeug and never at my file.
- **Trailing spaces in match phrases** break matching silently. Phrases pasted from Telegram often carry one. `TRIM()` fixes them.
- **Burmese normalisation** — combining marks can be stored in different orders while looking identical. Both the stored phrase and the incoming message go through `unicodedata.normalize("NFC", ...)`.
- **Save the file before running it.** Twice I debugged an empty module because the editor tab was unsaved.
- **`logging.INFO` prints the bot token** on every poll, in the httpx request URL. Kept at `WARNING`.

## Maintenance

**Backups.** `sales.db` is the only record. Copy it somewhere outside the project regularly — it's a single file, so a copy is a complete backup.

**The listener has to be running to catch sales.** Telegram holds undelivered updates for about 24 hours, so a short gap is recoverable, but anything longer is lost permanently. Currently runs on my laptop; should move to an always-on host.

## Known limitations

- A single reply can only record one unit. Customers sometimes buy the same product several times but pay once, so those sales are currently undercounted. Likely fix: put a quantity marker (`x3`) in the reply and parse it.
- `by_account` takes the currency from the first row. Fine while everything is MMK; would silently add currencies together if that changes.
- The account labels in the By day table are hardcoded in the template.

## To do

- [ ] Move the listener to an always-on host
- [ ] Multi-unit sales
- [x] Edit profit per product from the dashboard (Profit per sale section)
- [ ] CSV export
