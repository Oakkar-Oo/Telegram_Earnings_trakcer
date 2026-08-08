import unicodedata
from db import connect

N = lambda s: unicodedata.normalize("NFC", s)

ACCOUNTS = [
    (1858322772, "Account 1"),
    (1663017159, "Account 2"),   # fill in the user id
]

PRODUCTS = [
    ("Real sub", 15000.0, "MMK"),
    ("Ready 1",   8000.0, "MMK"),
    ("Ready 4",  20000.0, "MMK"),
]

# (account label, product name, phrase)
PHRASES = [
    ("Account 1", "Real sub", "Voucher code လေး order တင်ထားလိုက်ပါမယ်"),
    ("Account 1", "Ready 1",  "ဝယ်ပေးပါမယ်ခင်ဗျာ"),
    ("Account 1", "Ready 4",  "ပိုက်ဆံလဲရမှာမို"),
    ("Account 2", "Real sub", "Voucher လေး order တင်ထားပေးပါမယ်ရှင့်"),
    ("Account 2", "Ready 1",  "ဝယ်ပြီးရင်ပြောပေးပါမယ်နော်ရှင့်"),
    ("Account 2", "Ready 4",  "4subs လုံးဝယ်ပြီးရင်ပြောပါမယ်ရှင့်"),
]

with connect() as c:
    for user_id, label in ACCOUNTS:
        c.execute("INSERT INTO accounts (user_id, label) VALUES (?,?)", (user_id, label))
    for name, profit, currency in PRODUCTS:
        c.execute("INSERT INTO products (name, profit, currency) VALUES (?,?,?)",
                  (name, profit, currency))

    acc = {r["label"]: r["id"] for r in c.execute("SELECT id, label FROM accounts")}
    prod = {r["name"]: r["id"] for r in c.execute("SELECT id, name FROM products")}

    for label, product, phrase in PHRASES:
        c.execute("INSERT INTO phrases (product_id, account_id, phrase) VALUES (?,?,?)",
                  (prod[product], acc[label], N(phrase)))

with connect() as c:
    for r in c.execute("""
        SELECT a.label, p.name, ph.phrase
        FROM phrases ph
        JOIN accounts a ON a.id = ph.account_id
        JOIN products p ON p.id = ph.product_id
        ORDER BY a.label, p.name
    """):
        print(dict(r))