"""Command line: run the example AR picture and print the summary.

Usage:
    python -m accounts_receivable_tracker.cli --example
    python -m accounts_receivable_tracker.cli --csv examples/sample_invoices.csv --as-of 2026-11-30
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date

from .aging import build_ar, check_ar
from .commentary import draft_ar_commentary
from .follow_up import draft_invoice_follow_ups

EXAMPLE_AS_OF = "2026-11-30"


def _example_invoices() -> list[dict]:
    return [
        {"invoice": "INV-101", "customer": "Acme Corp",
         "issue_date": "2026-10-01", "due_date": "2026-10-31",
         "amount": 45000, "paid": 0},
        {"invoice": "INV-102", "customer": "Beta LLC",
         "issue_date": "2026-09-15", "due_date": "2026-10-15",
         "amount": 32000, "paid": 12000},
        {"invoice": "INV-103", "customer": "Acme Corp",
         "issue_date": "2026-08-01", "due_date": "2026-08-31",
         "amount": 60000, "paid": 0},
        {"invoice": "INV-104", "customer": "Gamma Inc",
         "issue_date": "2026-11-01", "due_date": "2026-12-01",
         "amount": 28000, "paid": 0},
        {"invoice": "INV-105", "customer": "Delta Co",
         "issue_date": "2026-10-20", "due_date": "2026-11-19",
         "amount": 15000, "paid": 15000},
        {"invoice": "INV-106", "customer": "Beta LLC",
         "issue_date": "2026-11-10", "due_date": "2026-12-10",
         "amount": 40000, "paid": 10000},
        {"invoice": "INV-107", "customer": "Epsilon Ltd",
         "issue_date": "2026-09-01", "due_date": "2026-09-30",
         "amount": 22000, "paid": 5000},
    ]


def _print_ar(ar: dict, include_follow_ups: bool = False) -> None:
    print(f"Accounts receivable as of {ar['as_of']}")
    for inv in ar["invoices"]:
        print(f"  {inv['invoice']} ({inv['customer']}): "
              f"${inv['amount']:,.0f} invoiced, ${inv['paid']:,.0f} paid, "
              f"${inv['balance']:,.0f} open, {inv['status']}"
              + (f", {inv['days_overdue']} days overdue"
                 if inv["days_overdue"] else ""))
    print(f"\nOutstanding: ${ar['total_outstanding']:,.0f} "
          f"(${ar['total_overdue']:,.0f} overdue, {ar['overdue_pct']}%)")
    print("Aging: " + ", ".join(
        f"{b}=${v:,.0f}" for b, v in ar["buckets"].items()))
    print(f"DSO: {ar['dso_days']} days")
    print("Chase list: " + ", ".join(
        f"{i['invoice']} ${i['balance']:,.0f} ({i['days_overdue']}d)"
        for i in ar["chase_list"]))
    print(f"Due in next 14 days: ${ar['due_soon_14d_total']:,.0f}")
    print("\nChecks")
    print(json.dumps(check_ar(ar), indent=2))
    print("\n" + draft_ar_commentary(ar))
    if include_follow_ups:
        drafts = draft_invoice_follow_ups(ar)
        print("\nInvoice follow-up drafts")
        if not drafts:
            print("No overdue invoices to follow up.")
        for draft in drafts:
            print(f"\nCustomer: {draft['customer']}")
            print(f"Subject: {draft['subject']}")
            print(draft["body"])
        print("\nReview each draft and verify payment status before sending.")


def _example(include_follow_ups: bool = False) -> None:
    _print_ar(build_ar(_example_invoices(), EXAMPLE_AS_OF), include_follow_ups)


def _from_csv(path: str, as_of: str, include_follow_ups: bool = False) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    invoices = [{
        "invoice": r["invoice"],
        "customer": r["customer"],
        "issue_date": r["issue_date"],
        "due_date": r["due_date"],
        "amount": float(r["amount"]),
        "paid": float(r.get("paid", 0) or 0),
    } for r in rows]
    _print_ar(build_ar(invoices, as_of), include_follow_ups)


def main(argv=None):
    p = argparse.ArgumentParser(description="Accounts Receivable Tracker")
    p.add_argument("--example", action="store_true", help="Run the built-in example")
    p.add_argument("--csv", help="Path to an invoices CSV "
                   "(invoice,customer,issue_date,due_date,amount,paid)")
    p.add_argument("--follow-ups", action="store_true",
                   help="Draft human-reviewed email follow-ups for overdue invoices")
    p.add_argument("--as-of", default=date.today().isoformat(),
                   help="As-of date YYYY-MM-DD (default today)")
    args = p.parse_args(argv)
    if args.example:
        _example(args.follow_ups)
        return 0
    if args.csv:
        _from_csv(args.csv, args.as_of, args.follow_ups)
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
