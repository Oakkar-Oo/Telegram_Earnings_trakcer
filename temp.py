import unicodedata
from db import connect

PHRASES = [
    ("Real sub", "Voucher လေး order တင်ထားပေးပါမယ်ရှင့် ရတာနဲ့ schedule ယူထားပေးပါမယ်နော် "),
    ("Ready 1",  "ဝယ်ပြီးရင်ပြောပေးပါမယ်နော်ရှင့် "),
    ("Ready 4",  "4subs လုံးဝယ်ပြီးရင်ပြောပါမယ်ရှင့် "),
]

with connect() as c:
    acc = c.execute("SELECT id FROM accounts WHERE label='Coshia'").fetchone()["id"]
    prod = {r["name"]: r["id"] for r in c.execute("SELECT id, name FROM products")}

    for name, phrase in PHRASES:
        c.execute("INSERT INTO phrases (product_id, account_id, phrase) VALUES (?,?,?)",
                  (prod[name], acc, unicodedata.normalize("NFC", phrase)))

with connect() as c:
    for r in c.execute("""
        SELECT a.label, p.name, ph.phrase FROM phrases ph
        JOIN accounts a ON a.id = ph.account_id
        JOIN products p ON p.id = ph.product_id ORDER BY a.label
    """):
        print(dict(r))