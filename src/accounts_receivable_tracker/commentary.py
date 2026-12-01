"""Deterministic draft commentary for an AR picture.

The text only repeats numbers the tracker actually produced. It never
invents a cause for a late payment, and it is always marked for human
review before it goes to a board, investor, or lender.
"""

from __future__ import annotations

from .aging import check_ar


def draft_ar_commentary(ar: dict) -> str:
    """Write a first-draft, one-paragraph summary of the receivables."""
    check = check_ar(ar)
    lines = [
        f"Draft AR summary as of {ar['as_of']}: "
        f"${check['total_outstanding']:,.0f} outstanding, "
        f"${check['total_overdue']:,.0f} overdue "
        f"({check['overdue_pct']}%).",
        f"DSO is {check['dso_days']} days.",
    ]
    if check["largest_overdue_invoice"]:
        lines.append(
            f"Largest overdue invoice: {check['largest_overdue_invoice']} "
            f"({check['largest_overdue_customer']}) at "
            f"${check['largest_overdue_balance']:,.0f}.")
    if check["oldest_overdue_invoice"]:
        lines.append(
            f"Oldest overdue invoice: {check['oldest_overdue_invoice']}, "
            f"{check['oldest_overdue_days']} days overdue.")
    lines.append(
        f"Collections expected in the next 14 days: "
        f"${check['due_soon_14d_total']:,.0f}.")
    if check["warnings"]:
        lines.append("Flags: " + " ".join(check["warnings"]))
    lines.append("Human review required before sharing — "
                 "check every invoice, date, and payment.")
    return " ".join(lines)
