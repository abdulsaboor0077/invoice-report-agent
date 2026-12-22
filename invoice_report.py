#!/usr/bin/env python3
"""
DEMO — Invoice / Report Automation (Python, standard library only)
--------------------------------------------------------------------
Portfolio demo for Abdul Saboor's Fiverr automation gigs.
Sample business, sample data — not a real client system.

What it does:
  Reads sales rows from a CSV (exported from Google Sheets / Excel),
  groups them by invoice, calculates subtotal / tax / total per invoice
  plus a monthly summary, and writes:
    - output/invoice_<id>.html   (clean printable invoice; print -> PDF)
    - output/monthly_summary.txt (totals by month and by product)

Cost: $0. Pure Python 3 standard library — no pip installs, no server.
In production this same logic can run as a Google Apps Script inside the
client's Google account (sheet -> PDF -> email), or as a script the
client runs on their own computer.

Usage:
  python3 invoice_report.py [input.csv] [output_dir]
  Defaults: sample_sales.csv, output/
"""

import csv
import html
import os
import sys
from collections import defaultdict
from datetime import date

# ---- Sample business config (demo) ----------------------------------------
BUSINESS = {
    "name": "Bright Smile Dental (DEMO)",
    "address": "12 Main Boulevard, Sample City",
    "email": "billing@example.com",
    "tax_rate": 0.05,          # 5% sample tax
    "currency": "$",
}


def load_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"invoice_id", "date", "customer", "item", "qty", "unit_price"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"CSV is missing columns: {sorted(missing)}")
        rows = []
        for raw in reader:
            rows.append({
                "invoice_id": raw["invoice_id"].strip(),
                "date": raw["date"].strip(),
                "customer": raw["customer"].strip(),
                "email": (raw.get("customer_email") or "").strip(),
                "item": raw["item"].strip(),
                "qty": float(raw["qty"]),
                "unit_price": float(raw["unit_price"]),
            })
    return rows


def group_invoices(rows):
    invoices = {}
    for r in rows:
        inv = invoices.setdefault(r["invoice_id"], {
            "invoice_id": r["invoice_id"],
            "date": r["date"],
            "customer": r["customer"],
            "email": r["email"],
            "lines": [],
        })
        inv["lines"].append(r)
    for inv in invoices.values():
        inv["subtotal"] = sum(l["qty"] * l["unit_price"] for l in inv["lines"])
        inv["tax"] = round(inv["subtotal"] * BUSINESS["tax_rate"], 2)
        inv["total"] = round(inv["subtotal"] + inv["tax"], 2)
    return sorted(invoices.values(), key=lambda i: (i["date"], i["invoice_id"]))


def money(amount):
    return f"{BUSINESS['currency']}{amount:,.2f}"


def invoice_html(inv):
    lines = "\n".join(
        "<tr><td>{}</td><td class='num'>{:g}</td><td class='num'>{}</td>"
        "<td class='num'>{}</td></tr>".format(
            html.escape(l["item"]), l["qty"],
            money(l["unit_price"]), money(l["qty"] * l["unit_price"]),
        )
        for l in inv["lines"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Invoice {html.escape(inv['invoice_id'])} — DEMO</title>
<style>
  body {{ font-family: Arial, Helvetica, sans-serif; margin: 40px; color: #1a1a2e; }}
  .demo {{ background: #fff3cd; border: 1px solid #e0c36a; padding: 8px 12px;
           border-radius: 6px; font-weight: bold; margin-bottom: 24px; }}
  header {{ display: flex; justify-content: space-between; border-bottom: 3px solid #0f766e;
            padding-bottom: 16px; margin-bottom: 24px; }}
  h1 {{ margin: 0; color: #0f766e; }}
  table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
  th, td {{ padding: 10px; border-bottom: 1px solid #ddd; text-align: left; }}
  th {{ background: #f0fdfa; }}
  .num {{ text-align: right; }}
  .totals {{ width: 300px; margin-left: auto; }}
  .totals td {{ border-bottom: none; }}
  .grand {{ font-weight: bold; font-size: 1.15em; color: #0f766e;
            border-top: 2px solid #0f766e; }}
  footer {{ margin-top: 32px; color: #666; font-size: 0.9em; }}
  @media print {{ .demo {{ display: none; }} body {{ margin: 16px; }} }}
</style>
</head>
<body>
<div class="demo">DEMO INVOICE — sample data, not a real bill</div>
<header>
  <div>
    <h1>{html.escape(BUSINESS['name'])}</h1>
    <div>{html.escape(BUSINESS['address'])}</div>
    <div>{html.escape(BUSINESS['email'])}</div>
  </div>
  <div>
    <div><strong>Invoice:</strong> {html.escape(inv['invoice_id'])}</div>
    <div><strong>Date:</strong> {html.escape(inv['date'])}</div>
    <div><strong>Billed to:</strong> {html.escape(inv['customer'])}</div>
    <div>{html.escape(inv['email'])}</div>
  </div>
</header>
<table>
  <tr><th>Item</th><th class="num">Qty</th><th class="num">Unit price</th><th class="num">Amount</th></tr>
  {lines}
</table>
<table class="totals">
  <tr><td>Subtotal</td><td class="num">{money(inv['subtotal'])}</td></tr>
  <tr><td>Tax ({BUSINESS['tax_rate']:.0%})</td><td class="num">{money(inv['tax'])}</td></tr>
  <tr class="grand"><td>Total due</td><td class="num">{money(inv['total'])}</td></tr>
</table>
<footer>Thank you for your business. Generated automatically from sales data on {date.today().isoformat()}.</footer>
</body>
</html>
"""


def monthly_summary(invoices, rows):
    by_month = defaultdict(float)
    by_item = defaultdict(float)
    for inv in invoices:
        by_month[inv["date"][:7]] += inv["total"]  # YYYY-MM
    for r in rows:
        by_item[r["item"]] += r["qty"] * r["unit_price"]

    out = [f"{BUSINESS['name']} — Monthly Summary (DEMO)",
           f"Generated: {date.today().isoformat()}",
           f"Invoices: {len(invoices)}",
           "",
           "Revenue by month (incl. tax):"]
    for month in sorted(by_month):
        out.append(f"  {month}: {money(by_month[month])}")
    out += ["", "Sales by item (excl. tax):"]
    for item, total in sorted(by_item.items(), key=lambda kv: -kv[1]):
        out.append(f"  {item}: {money(total)}")
    out += ["", f"Grand total invoiced: {money(sum(i['total'] for i in invoices))}"]
    return "\n".join(out) + "\n"


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    input_csv = argv[1] if len(argv) > 1 else os.path.join(here, "sample_sales.csv")
    output_dir = argv[2] if len(argv) > 2 else os.path.join(here, "output")
    os.makedirs(output_dir, exist_ok=True)

    rows = load_rows(input_csv)
    invoices = group_invoices(rows)

    for inv in invoices:
        path = os.path.join(output_dir, f"invoice_{inv['invoice_id']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(invoice_html(inv))
        print(f"Wrote {path}  total {money(inv['total'])}")

    summary_path = os.path.join(output_dir, "monthly_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(monthly_summary(invoices, rows))
    print(f"Wrote {summary_path}")


if __name__ == "__main__":
    main(sys.argv)
