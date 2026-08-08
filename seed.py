import unicodedata
from db import connect

# Keep only a distinctive run of words, not the whole reply.
# Shorter phrases survive small edits to your template.
PHRASE = "Voucher code လေး order တင်ထားလိုက်ပါမယ်ဗျ"

with connect() as c:
    c.execute(
        "INSERT INTO products (name, match_phrase, profit, currency) VALUES (?,?,?,?)",
        ("Real sub", unicodedata.normalize("NFC", PHRASE), 10000.0, "MMK"),
    )

with connect() as c:
    for row in c.execute("SELECT id, name, match_phrase, profit, currency FROM products"):
        print(dict(row))