from datetime import datetime, timedelta, timezone
from flask import Flask, render_template
from db import connect

app = Flask(__name__)

# Myanmar is UTC+6:30 and never changes for daylight saving
MM = timezone(timedelta(hours=6, minutes=30))

def totals_for(c, where):
    return c.execute(f"""
        SELECT a.label, p.name, s.currency,
               COUNT(*) AS units,
               SUM(s.profit) AS total
        FROM sales s
        JOIN products p ON p.id = s.product_id
        JOIN accounts a ON a.id = s.account_id
        WHERE {where}
        GROUP BY a.label, p.name, s.currency
        ORDER BY a.label, total DESC
    """).fetchall()

def by_account(rows):
    grouped = {}
    for r in rows:
        grouped.setdefault(r["label"], []).append(r)
    return grouped

@app.route("/")
def index():
    now = datetime.now(MM)

    with connect() as c:
        today = totals_for(c,
            "date(s.sold_at, '+6 hours', '+30 minutes')"
            " = date('now', '+6 hours', '+30 minutes')")

        month = totals_for(c,
            "strftime('%Y-%m', s.sold_at, '+6 hours', '+30 minutes')"
            " = strftime('%Y-%m', 'now', '+6 hours', '+30 minutes')")

    return render_template("index.html",
                           today=by_account(today),
                           month=by_account(month),
                           today_label=now.strftime("%A, %d %B %Y"),
                           month_label=now.strftime("%B %Y"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)