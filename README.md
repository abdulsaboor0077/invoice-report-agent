# DEMO — Invoice / Report Automation (Python, $0)

**Portfolio demo** for Abdul Saboor's Fiverr automation gigs. Sample business ("Bright Smile Dental"), sample data — not a real client system.

## The business problem
Sales live in a spreadsheet, and someone manually types invoices and monthly totals — slow and error-prone. This demo turns the raw rows into clean invoices and a summary automatically.

## What it does
- Reads `sample_sales.csv` (the kind of file exported from Google Sheets/Excel).
- Groups rows into invoices, calculates subtotal, 5% sample tax and total.
- Writes one printable HTML invoice per invoice into `output/` (open in a browser → Print → Save as PDF).
- Writes `output/monthly_summary.txt` with revenue by month and sales by item.

## Cost
**$0.** Pure Python 3 standard library — nothing to install, no server, no API.

## Run it
```bash
cd demos/invoice-report
python3 invoice_report.py
# optional: python3 invoice_report.py my_sales.csv my_output_folder
```
Then open any `output/invoice_*.html` in a browser to see the invoice.

## Input format (CSV columns)
`invoice_id, date (YYYY-MM-DD), customer, customer_email, item, qty, unit_price`
One row per invoice line; rows sharing an `invoice_id` become one invoice. See `sample_sales.csv`.

## Production version for a client
Two zero-cost options, client's choice:
1. **Google Apps Script version** — runs inside the client's Google account: sheet rows → PDF invoice → emailed to the customer automatically, plus a monthly summary email. No computer needs to stay on.
2. **Script version** — this Python tool adapted to the client's columns, tax rate, currency and branding, run on their own computer.

Either way the client owns the data and the system; Abdul never pays for hosting or APIs.
