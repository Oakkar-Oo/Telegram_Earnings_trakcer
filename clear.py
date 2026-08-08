from db import connect

with connect() as c:
    rows = c.execute("""
        SELECT s.id, p.name, s.profit, s.currency, s.sold_at
        FROM sales s JOIN products p ON p.id = s.product_id
        ORDER BY s.id
    """).fetchall()

if not rows:
    print("No sales to delete.")
else:
    for r in rows:
        print(dict(r))
    print(f"\n{len(rows)} row(s) above will be deleted.")

    if input("Type DELETE to confirm: ") == "DELETE":
        with connect() as c:
            c.execute("DELETE FROM sales")
        print("Sales cleared.")
    else:
        print("Cancelled — nothing changed.")