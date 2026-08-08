from db import connect

ACCOUNTS = [(1858322772, "Account 1"), (1663017159, "Account 2")]

with connect() as c:
    # New tables. Existing products and sales are untouched.
    c.executescript("""
    CREATE TABLE IF NOT EXISTS accounts (
        id       INTEGER PRIMARY KEY,
        user_id  INTEGER NOT NULL UNIQUE,
        label    TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS phrases (
        id          INTEGER PRIMARY KEY,
        product_id  INTEGER NOT NULL REFERENCES products(id),
        account_id  INTEGER NOT NULL REFERENCES accounts(id),
        phrase      TEXT NOT NULL
    );
    """)

    for user_id, label in ACCOUNTS:
        c.execute("INSERT OR IGNORE INTO accounts (user_id, label) VALUES (?,?)",
                  (user_id, label))

    first = c.execute("SELECT id FROM accounts WHERE user_id = ?",
                      (ACCOUNTS[0][0],)).fetchone()["id"]

    # Move each product's existing phrase into the new table, as account 1's
    for p in c.execute("SELECT id, match_phrase FROM products").fetchall():
        c.execute("INSERT INTO phrases (product_id, account_id, phrase) VALUES (?,?,?)",
                  (p["id"], first, p["match_phrase"]))

    # Tag existing sales as account 1, since that's the only one running so far
    cols = [r[1] for r in c.execute("PRAGMA table_info(sales)")]
    if "account_id" not in cols:
        c.execute("ALTER TABLE sales ADD COLUMN account_id INTEGER REFERENCES accounts(id)")
        c.execute("UPDATE sales SET account_id = ?", (first,))

    # No longer used — phrases live in their own table now
    c.execute("ALTER TABLE products DROP COLUMN match_phrase")

with connect() as c:
    for r in c.execute("""
        SELECT a.label, p.name, ph.phrase FROM phrases ph
        JOIN accounts a ON a.id = ph.account_id
        JOIN products p ON p.id = ph.product_id
    """):
        print(dict(r))
    print(c.execute("SELECT COUNT(*) FROM sales").fetchone()[0], "sales preserved")