"""Track accounts receivable: aging, DSO, and the collections chase list.

Each invoice is a dict with:
    invoice: str       — e.g. "INV-101"
    customer: str      — e.g. "Acme Corp"
    issue_date: str    — "YYYY-MM-DD"
    due_date: str      — "YYYY-MM-DD"
    amount: float      — invoiced amount
    paid: float        — amount paid so far (default 0)

The tracker returns, per invoice, the balance, days overdue and aging
bucket, plus totals: outstanding, overdue, aging buckets, DSO (days
sales outstanding), per-customer totals, a ranked chase list of
overdue invoices, and the collections expected in the next 14 days.
"""

from __future__ import annotations

from datetime import date

BUCKETS = ["current", "1-30", "31-60", "61-90", "90+"]


def _parse_date(value: str) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def _bucket(days_overdue: int) -> str:
    if days_overdue <= 0:
        return "current"
    if days_overdue <= 30:
        return "1-30"
    if days_overdue <= 60:
        return "31-60"
    if days_overdue <= 90:
        return "61-90"
    return "90+"


def build_ar(invoices: list[dict], as_of: str | date) -> dict:
    """Build the AR picture as of a given date."""
    as_of_date = _parse_date(as_of)
    built = []
    for inv in invoices:
        amount = float(inv["amount"])
        paid = float(inv.get("paid", 0))
        if amount < 0:
            raise ValueError(f"Invoice {inv.get('invoice')!r}: "
                             f"amount must not be negative, got {amount}")
        if paid < 0 or paid > amount:
            raise ValueError(f"Invoice {inv.get('invoice')!r}: paid "
                             f"({paid}) must be between 0 and the amount "
                             f"({amount})")
        issue = _parse_date(inv["issue_date"])
        due = _parse_date(inv["due_date"])
        balance = round(amount - paid, 2)
        days_overdue = max(0, (as_of_date - due).days) if balance > 0 else 0
        days_until_due = (due - as_of_date).days if balance > 0 else 0
        built.append({
            "invoice": inv["invoice"],
            "customer": inv["customer"],
            "issue_date": issue.isoformat(),
            "due_date": due.isoformat(),
            "amount": round(amount, 2),
            "paid": round(paid, 2),
            "balance": balance,
            "days_overdue": days_overdue,
            "days_until_due": days_until_due,
            "bucket": _bucket(days_overdue) if balance > 0 else "paid",
            "status": "paid" if balance == 0 else (
                "overdue" if days_overdue > 0 else "current"),
        })

    open_invoices = [i for i in built if i["balance"] > 0]
    buckets = {b: round(sum(i["balance"] for i in open_invoices
                            if i["bucket"] == b), 2) for b in BUCKETS}
    total_outstanding = round(sum(i["balance"] for i in open_invoices), 2)
    overdue = [i for i in open_invoices if i["days_overdue"] > 0]
    total_overdue = round(sum(i["balance"] for i in overdue), 2)
    total_invoiced = round(sum(i["amount"] for i in built), 2)
    if built and total_invoiced > 0:
        earliest = min(_parse_date(i["issue_date"]) for i in built)
        period_days = max(1, (as_of_date - earliest).days)
        dso = round(total_outstanding / total_invoiced * period_days, 1)
    else:
        period_days = 0
        dso = None

    customer_totals: dict[str, float] = {}
    for i in open_invoices:
        customer_totals[i["customer"]] = round(
            customer_totals.get(i["customer"], 0) + i["balance"], 2)
    chase = sorted(overdue, key=lambda i: (-i["balance"], -i["days_overdue"]))
    due_soon = [i for i in open_invoices
                if 0 <= i["days_until_due"] <= 14]

    return {
        "as_of": as_of_date.isoformat(),
        "invoices": built,
        "buckets": buckets,
        "total_outstanding": total_outstanding,
        "total_overdue": total_overdue,
        "overdue_pct": round(total_overdue / total_outstanding * 100, 1)
        if total_outstanding else 0.0,
        "total_invoiced": total_invoiced,
        "period_days": period_days,
        "dso_days": dso,
        "customer_totals": customer_totals,
        "chase_list": chase,
        "due_soon_14d": due_soon,
        "due_soon_14d_total": round(sum(i["balance"] for i in due_soon), 2),
    }


def check_ar(ar: dict) -> dict:
    """Check an AR picture for the things a CFO would flag first.

    Returns plain facts only — no invented causes. A warning is raised
    when more than half the outstanding balance is overdue, when any
    invoice is 90+ days overdue, or when DSO is over 60 days.
    """
    warnings = []
    if ar["overdue_pct"] >= 50:
        warnings.append(
            f"{ar['overdue_pct']}% of outstanding is overdue.")
    oldest = sorted(ar["chase_list"], key=lambda i: -i["days_overdue"])
    very_old = [i for i in oldest if i["days_overdue"] > 90]
    for i in very_old:
        warnings.append(
            f"{i['invoice']} ({i['customer']}) is {i['days_overdue']} days "
            f"overdue on ${i['balance']:,.0f}.")
    if ar["dso_days"] is not None and ar["dso_days"] > 60:
        warnings.append(f"DSO is {ar['dso_days']} days.")
    largest = ar["chase_list"][0] if ar["chase_list"] else None
    oldest_invoice = oldest[0] if oldest else None
    return {
        "total_outstanding": ar["total_outstanding"],
        "total_overdue": ar["total_overdue"],
        "overdue_pct": ar["overdue_pct"],
        "dso_days": ar["dso_days"],
        "buckets": ar["buckets"],
        "largest_overdue_invoice": largest["invoice"] if largest else None,
        "largest_overdue_customer": largest["customer"] if largest else None,
        "largest_overdue_balance": largest["balance"] if largest else None,
        "oldest_overdue_invoice": oldest_invoice["invoice"] if oldest_invoice else None,
        "oldest_overdue_days": oldest_invoice["days_overdue"] if oldest_invoice else None,
        "due_soon_14d_total": ar["due_soon_14d_total"],
        "warnings": warnings,
    }
