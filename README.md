# Accounts Receivable Tracker

[![Tests](https://github.com/dhkcapital3-hub/accounts-receivable-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/dhkcapital3-hub/accounts-receivable-tracker/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml)

Small, auditable accounts receivable tracking for startups and
fractional CFOs.

No API keys. No network calls. No black box. Every number can be
traced back to its inputs, and every draft summary is marked
for human review before it goes to a board, investor, or lender.

Built by Diana Kwon.

## Who it's for

The founder or fractional CFO who needs to know exactly who owes
what, how late it is, and who to call first — before a late invoice
turns into a cash problem.

## What it does

- **Aging buckets** — current, 1–30, 31–60, 61–90, and 90+ days
  overdue, by dollars.
- **Overdue totals** — how much is overdue and what share of the
  outstanding balance that is.
- **DSO** — days sales outstanding, from the invoices themselves.
- **Per-customer totals** — who owes the most, in one place.
- **Chase list** — overdue invoices ranked by balance, so the
  biggest dollars get called first.
- **Due soon** — the collections expected in the next 14 days.
- **Draft AR commentary** — deterministic first-draft text with
  the exact numbers filled in. It never invents a reason a customer
  is late.
- **Invoice follow-ups** — draft overdue-invoice emails with a tone
  based on how late the invoice is. Drafts include the open balance
  and due date, and must be reviewed before sending.

## Install

```bash
pip install git+https://github.com/dhkcapital3-hub/accounts-receivable-tracker.git
```

Or from source:

```bash
git clone https://github.com/dhkcapital3-hub/accounts-receivable-tracker.git
cd accounts-receivable-tracker
pip install -e ".[dev]"
```

## Quick start

```bash
python -m accounts_receivable_tracker.cli --example
```

Or with your own CSV (`invoice,customer,issue_date,due_date,amount,paid`):

```bash
python -m accounts_receivable_tracker.cli --csv examples/sample_invoices.csv --as-of 2026-11-30
```

Add `--follow-ups` to include email drafts for overdue invoices:

```bash
python -m accounts_receivable_tracker.cli --csv examples/sample_invoices.csv --follow-ups
```

The tracker never sends email or assumes a customer's reason for
late payment. Verify the balance and payment status before sending
each draft.

The example, as of Nov 30, 2026: $200,000 outstanding, $142,000 of
it overdue (71.0%), DSO 100.0 days. The largest overdue invoice is
INV-103 (Acme Corp) at $60,000, 91 days overdue — and it is also the
oldest. $58,000 is expected in the next 14 days.

In Python:

```python
from accounts_receivable_tracker import build_ar

ar = build_ar([
    {"invoice": "INV-101", "customer": "Acme Corp",
     "issue_date": "2026-10-01", "due_date": "2026-10-31",
     "amount": 45000, "paid": 0},
    {"invoice": "INV-102", "customer": "Beta LLC",
     "issue_date": "2026-09-15", "due_date": "2026-10-15",
     "amount": 32000, "paid": 12000},
], as_of="2026-11-30")
print(ar["total_outstanding"])  # 65000.0
print([i["invoice"] for i in ar["chase_list"]])  # ['INV-101', 'INV-102']
```

## Tests

```bash
python -m pytest tests -q
```

Tests also run automatically on every push via GitHub Actions.

## Companion tools

[ai-cfo-toolkit](https://github.com/dhkcapital3-hub/ai-cfo-toolkit)
— the monthly close: budget vs actual variance, bear/base/bull
forecasts, cash runway, and a one-page monthly CFO pack.

[annual-budget-builder](https://github.com/dhkcapital3-hub/annual-budget-builder)
— turn last year's actuals into next year's monthly budget: growth
per line, seasonality phasing, quarterly totals, and a draft summary.

[cash-flow-forecaster](https://github.com/dhkcapital3-hub/cash-flow-forecaster)
— the 13-week cash view: weekly receipts and payments, rolling
ending cash, and the week the cash goes negative.

## Status

v0.1.0 — early, focused, and intentionally small. The next steps
are real-world use: try it on your real invoice list, file issues
for the buckets, chase rules, and DSO definitions your business
actually needs, and tell us what the tracker is missing.

## License

MIT — see `LICENSE`.
