import unicodedata
from db import connect

PRODUCTS = [
    ("Ready 1", "ဝယ်ပေးပါမယ်ခင်ဗျာ", 8000.0, "MMK"),
    ("Ready 4", "ပိုက်ဆံလဲရမှာမို", 20000.0, "MMK"),
]

with connect() as c:
    for name, phrase, profit, currency in PRODUCTS:
        c.execute(
            "INSERT INTO products (name, match_phrase, profit, currency) VALUES (?,?,?,?)",
            (name, unicodedata.normalize("NFC", phrase), profit, currency),
        )

with connect() as c:
    for r in c.execute("SELECT id, name, profit, currency FROM products"):
        print(dict(r))