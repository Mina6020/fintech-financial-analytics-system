"""Analyze synthetic payments with SQLite and export an HTML report."""
import argparse
import sqlite3
from html import escape
from pathlib import Path

QUERY = """
SELECT month, merchant, COUNT(*) AS transactions,
       SUM(amount_cents) AS volume_cents,
       SUM(revenue_cents) AS revenue_cents,
       SUM(cost_cents) AS cost_cents,
       SUM(revenue_cents - cost_cents) AS contribution_cents
FROM payments
GROUP BY month, merchant
ORDER BY month, merchant
"""

def synthetic_rows():
    # Fictional transactions. Amounts make basis-point fees exact in cents.
    for month, counts in enumerate(((100, 80), (130, 100)), 1):
        for merchant, count, amount, rate, cost in (
            ("Merchant A", counts[0], 20000, 12, 4),
            ("Merchant B", counts[1], 30000, 9 if month == 1 else 7, 4),
        ):
            for index in range(count):
                yield (month, merchant, index, amount,
                       amount * rate // 10000, amount * cost // 10000)

def summarize():
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE payments (
            month INTEGER, merchant TEXT, transaction_index INTEGER,
            amount_cents INTEGER, revenue_cents INTEGER, cost_cents INTEGER,
            PRIMARY KEY (month, merchant, transaction_index))""")
        db.executemany("INSERT INTO payments VALUES (?, ?, ?, ?, ?, ?)", synthetic_rows())
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(QUERY)]

def report(rows):
    months = sorted({r["month"] for r in rows})
    totals = {m: sum(r["volume_cents"] for r in rows if r["month"] == m) for m in months}
    max_volume = max(totals.values(), default=1) or 1
    bars = "".join(f'<p>Month {m} · volume {v/100:,.2f}</p>'
                   f'<div class="bar" style="width:{100*v/max_volume:.1f}%"></div>'
                   for m, v in totals.items())
    table = "".join("<tr>" + "".join(f"<td>{value}</td>" for value in
                    (r["month"], escape(r["merchant"]), r["transactions"],
                     *(f'{r[k]/100:,.2f}' for k in ("volume_cents", "revenue_cents",
                                                      "cost_cents", "contribution_cents"))))
                    + "</tr>" for r in rows)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Payments transaction analysis</title><style>
    body{{font:16px/1.5 system-ui;background:#eef3f8;color:#172b4d;max-width:950px;margin:auto;padding:24px}}
    section{{background:white;padding:20px;border-radius:14px;margin:16px 0;overflow:auto}}
    .bar{{height:18px;background:#087e8b;border-radius:6px}}table{{border-collapse:collapse;width:100%}}
    td,th{{padding:8px;text-align:right;border-bottom:1px solid #dbe4ed}}
    </style><h1>Payments transaction analysis</h1><p>Synthetic data · single currency</p>
    <section><h2>Payment volume</h2>{bars}</section><section><h2>Merchant economics</h2>
    <table><thead><tr><th>Month</th><th>Merchant</th><th>Count</th><th>Volume</th>
    <th>Revenue</th><th>Cost</th><th>Contribution</th></tr></thead><tbody>{table}</tbody></table>
    </section><p>Contribution excludes fixed costs. Values are rounded to two decimals.</p></html>"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("payments-report.html"))
    args = parser.parse_args()
    args.output.write_text(report(summarize()), encoding="utf-8")
    print("Wrote", args.output)

if __name__ == "__main__":
    main()
