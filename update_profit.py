from db import connect

NEW_PROFIT = 20000.0        # change this to your real figure

with connect() as c:
    c.execute("UPDATE products SET profit = ? WHERE name = ?", (NEW_PROFIT, "Real sub"))

with connect() as c:
    for r in c.execute("SELECT id, name, profit, currency FROM products"):
        print(dict(r))