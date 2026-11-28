from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from flask import Flask, render_template, request, redirect, url_for, abort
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
        g = grouped.setdefault(r["label"], {"rows": [], "total": 0, "units": 0,
                                            "currency": r["currency"]})
        g["rows"].append(r)
        g["total"] += r["total"]
        g["units"] += r["units"]
    return grouped

def daily(c):
    return c.execute("""
        SELECT date(s.sold_at, '+6 hours', '+30 minutes') AS day,
               a.label,
               SUM(s.profit) AS total,
               s.currency
        FROM sales s JOIN accounts a ON a.id = s.account_id
        GROUP BY day, a.label, s.currency
        ORDER BY day ASC
    """).fetchall()
def by_day(rows):
    days = {}
    for r in rows:
        d = days.setdefault(r["day"], {"accounts": {}, "total": 0,
                                       "currency": r["currency"]})
        d["accounts"][r["label"]] = r["total"]
        d["total"] += r["total"]

    grand = {"accounts": {}, "total": 0, "currency": None}
    for d in days.values():
        grand["total"] += d["total"]
        grand["currency"] = d["currency"]
        for label, amount in d["accounts"].items():
            grand["accounts"][label] = grand["accounts"].get(label, 0) + amount

    return {"days": days, "grand": grand}
def same_origin():
    """Blocks other websites in the browser from posting to this dashboard."""
    origin = request.headers.get("Origin") or request.headers.get("Referer")
    if not origin:
        return True
    return urlparse(origin).netloc == request.host

@app.post("/profit")
def set_profit():
    if not same_origin():
        abort(403)
    try:
        product_id = int(request.form["product_id"])
        profit = float(request.form["profit"].replace(",", "").strip())
    except (KeyError, ValueError):
        return redirect(url_for("index", msg="Enter a number for the profit.") + "#profit")
    if profit < 0:
        return redirect(url_for("index", msg="Profit can't be negative.") + "#profit")

    since = request.form.get("since", "").strip()
    if since:
        try:
            datetime.strptime(since, "%Y-%m-%d")
        except ValueError:
            return redirect(url_for("index", msg="Pick a valid date.") + "#profit")

    with connect() as c:
        product = c.execute("SELECT name FROM products WHERE id = ?",
                            (product_id,)).fetchone()
        if product is None:
            abort(404)
        c.execute("UPDATE products SET profit = ? WHERE id = ?", (profit, product_id))
        msg = f"{product['name']}: new sales now count {profit:,.0f}."
        if since:
            # Past sales on or after this Myanmar date get the new profit too
            n = c.execute(
                "UPDATE sales SET profit = ? WHERE product_id = ?"
                " AND date(sold_at, '+6 hours', '+30 minutes') >= ?",
                (profit, product_id, since)).rowcount
            msg += f" Also updated {n} past sale(s) since {since}."
    return redirect(url_for("index", msg=msg) + "#profit")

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

        history = by_day(daily(c))
        products = c.execute(
            "SELECT id, name, profit, currency FROM products ORDER BY id").fetchall()

    return render_template("index.html",
                           today=by_account(today),
                           month=by_account(month),
                           history=history,
                           products=products,
                           msg=request.args.get("msg"),
                           today_label=now.strftime("%A, %d %B %Y"),
                           month_label=now.strftime("%B %Y"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)