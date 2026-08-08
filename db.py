import sqlite3
from pathlib import Path

# Build the path from where db.py itself sits, so sales.db always lands
# next to your code no matter which folder the terminal is in.
DB_PATH = Path(__file__).parent / "sales.db"

# One row per product you sell.
#   match_phrase = the words we look for in your auto-reply
#   profit       = what you currently make on one sale
SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id       INTEGER PRIMARY KEY,
    user_id  INTEGER NOT NULL UNIQUE,
    label    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id        INTEGER PRIMARY KEY,
    name      TEXT NOT NULL,
    profit    REAL NOT NULL,
    currency  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS phrases (
    id          INTEGER PRIMARY KEY,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    account_id  INTEGER NOT NULL REFERENCES accounts(id),
    phrase      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sales (
    id          INTEGER PRIMARY KEY,
    chat_id     INTEGER NOT NULL,
    message_id  INTEGER NOT NULL,
    account_id  INTEGER NOT NULL REFERENCES accounts(id),
    customer    TEXT,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    profit      REAL NOT NULL,
    currency    TEXT NOT NULL,
    sold_at     TEXT NOT NULL,
    UNIQUE (chat_id, message_id)
);
"""

def connect():
    conn = sqlite3.connect(DB_PATH)
    # Lets you read results as row["profit"] instead of row[3]
    conn.row_factory = sqlite3.Row
    return conn

# Runs only when you do "python db.py", not when another file imports this
if __name__ == "__main__":
    with connect() as conn:
        conn.executescript(SCHEMA)
    print(f"Ready: {DB_PATH}")