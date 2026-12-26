"""Fictional payments-business planning model and HTML dashboard."""
import argparse
from dataclasses import dataclass, replace
from html import escape
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent

@dataclass(frozen=True)
class Assumptions:
    volume: float = 5_000_000
    growth: float = 0.02
    net_bps: float = 9.2
    cost_bps: float = 3.2
    fixed_cost: float = 4000
    opening_cash: float = 18000
    months: int = 12

def project(a):
    values = (a.volume, a.growth, a.net_bps, a.cost_bps, a.fixed_cost, a.opening_cash)
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite")
    if min(a.volume, a.net_bps, a.cost_bps, a.fixed_cost, a.opening_cash) < 0 or a.growth <= -1:
        raise ValueError("Invalid financial assumptions")
    if not 1 <= a.months <= 60:
        raise ValueError("Horizon must be between 1 and 60 months")
    cash, volume, rows = a.opening_cash, a.volume, []
    for month in range(1, a.months + 1):
        revenue = volume * a.net_bps / 10000
        variable = volume * a.cost_bps / 10000
        contribution = revenue - variable
        net = contribution - a.fixed_cost
        cash += net
        rows.append(dict(month=month, volume=volume, revenue=revenue, variable=variable,
                         contribution=contribution, net=net, cash=cash))
        volume *= 1 + a.growth
    return rows

def break_even(a):
    spread = (a.net_bps - a.cost_bps) / 10000
    return a.fixed_cost / spread if spread > 0 else None

def scenarios():
    base = Assumptions()
    return {"Downside": replace(base, growth=0.005, net_bps=8.0, cost_bps=3.6),
            "Base": base,
            "Upside": replace(base, growth=0.035, net_bps=10.0, cost_bps=3.0)}

def chart(paths):
    colors = ["#c46239", "#087e8b", "#4169b2"]
    all_values = [r["cash"] for rows in paths.values() for r in rows]
    lo, hi = min(0, min(all_values)), max(1, max(all_values))
    span = hi - lo or 1
    x = lambda i, n: 100 + 600 * i / max(1, n - 1)
    y = lambda v: 330 - (v - lo) / span * 220
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="420" viewBox="0 0 800 420" role="img">',
             '<title>Cash balance by scenario</title><rect width="800" height="420" rx="16" fill="#f3f6fa"/>',
             '<g font-family="Arial,sans-serif"><text x="28" y="40" font-size="24" font-weight="700" fill="#172b4d">Cash balance by scenario</text>',
             '<text x="28" y="65" font-size="14" fill="#52637a">Fictional payments business · monthly closing cash</text>']
    for i in range(5):
        v = lo + span * i / 4
        yy = y(v)
        parts.append(f'<path d="M 100 {yy:.1f} H 720" stroke="#d5dfeb"/><text x="90" y="{yy+4:.1f}" text-anchor="end" font-size="12" fill="#52637a">{v:,.0f}</text>')
    for j, (name, rows) in enumerate(paths.items()):
        points = " ".join(f'{x(i,len(rows)):.1f},{y(r["cash"]):.1f}' for i,r in enumerate(rows))
        parts.append(f'<polyline points="{points}" fill="none" stroke="{colors[j]}" stroke-width="3"/>')
        parts.append(f'<rect x="{30+j*240}" y="375" width="14" height="14" rx="3" fill="{colors[j]}"/><text x="{52+j*240}" y="387" font-size="14" fill="#334155">{escape(name)}</text>')
    n = len(next(iter(paths.values())))
    for i in sorted(set([0, n//2, n-1])):
        parts.append(f'<text x="{x(i,n):.1f}" y="352" text-anchor="middle" font-size="12" fill="#52637a">M{i+1}</text>')
    return "".join(parts) + "</g></svg>"

def render():
    assumptions = scenarios()
    paths = {name: project(a) for name, a in assumptions.items()}
    svg = chart(paths)
    sections = []
    for name, rows in paths.items():
        a = assumptions[name]
        be = break_even(a)
        be_text = f"{be:,.0f}" if be is not None else "No positive contribution spread"
        first_negative = next((r["month"] for r in rows if r["cash"] < 0), None)
        risk = f"Month {first_negative}" if first_negative else "Not reached"
        table = "".join("<tr>" + "".join(f"<td>{r[k]:,.0f}</td>" for k in
                        ("month","volume","revenue","variable","contribution","net","cash")) + "</tr>" for r in rows)
        sections.append(f"""<section><h2>{escape(name)} scenario</h2>
        <p>Growth {a.growth:.1%} monthly · net {a.net_bps:g} bp · variable cost {a.cost_bps:g} bp</p>
        <div class="cards"><article>Closing cash<strong>{rows[-1]['cash']:,.0f}</strong></article>
        <article>Break-even volume<strong>{be_text}</strong></article>
        <article>First negative cash<strong>{risk}</strong></article></div>
        <div class="scroll"><table><thead><tr><th>Month</th><th>Volume</th><th>Revenue</th><th>Variable cost</th><th>Contribution</th><th>Net cash</th><th>Cash</th></tr></thead><tbody>{table}</tbody></table></div></section>""")
    html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Fintech financial analytics</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#eef3f8;color:#172b4d;font:15px/1.5 system-ui,sans-serif}}
    main{{max-width:1100px;margin:auto;padding:30px 18px}}h1,h2,p{{margin:0 0 12px}}
    section,article{{background:white;border:1px solid #dbe4ed;border-radius:15px;padding:20px;margin:12px 0}}
    .tag{{color:#087e8b;font-weight:700;letter-spacing:.12em;font-size:12px}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
    strong{{display:block;color:#087e8b;font-size:23px}}svg{{width:100%;height:auto}}table{{width:100%;border-collapse:collapse;font-size:13px}}
    th,td{{padding:8px;text-align:right;border-bottom:1px solid #dbe4ed}}.scroll{{overflow:auto}}@media(max-width:650px){{.cards{{grid-template-columns:1fr}}}}
    </style><main><p class="tag">FICTIONAL FINTECH PLANNING DEMO</p><h1>Financial analytics workbench</h1>
    <p>Explore how volume, pricing and variable costs affect contribution and cash.</p>
    <section>{svg}</section>{''.join(sections)}
    <section><h2>Interpretation and limits</h2><p>Cash is a simplified roll-forward assuming immediate collection and payment.
    Negative cash indicates a funding gap. The model excludes tax, financing and capital expenditure.
    Scenarios are assumptions, not forecasts or investment recommendations.</p></section></main></html>"""
    return svg, html

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=ROOT)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    svg, html = render()
    (args.output / "preview.svg").write_text(svg, encoding="utf-8")
    (args.output / "dashboard.html").write_text(html, encoding="utf-8")
    print("Generated preview.svg and dashboard.html in", args.output)

if __name__ == "__main__":
    main()
