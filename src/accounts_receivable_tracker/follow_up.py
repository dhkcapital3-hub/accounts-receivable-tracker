"""Deterministic, human-reviewed invoice follow-up email drafts."""

from __future__ import annotations


def draft_invoice_follow_ups(ar: dict) -> list[dict]:
    """Draft one follow-up for each overdue invoice with an open balance."""
    drafts = []
    for invoice in ar["chase_list"]:
        days = invoice["days_overdue"]
        if days <= 30:
            opening = "I'm following up on the invoice below, which is now past due."
            request = (
                "Could you let us know when we can expect payment? "
                "Please let me know if you need another copy of the invoice."
            )
        elif days <= 60:
            opening = "I'm checking in again about the past-due invoice below."
            request = (
                "Could you confirm its payment status and expected payment date? "
                "Please let me know if there is anything holding up payment."
            )
        else:
            opening = "I'm following up again regarding the overdue invoice below."
            request = (
                "Please confirm the payment status and expected payment date. "
                "If there is an issue with the invoice, let us know so we can "
                "work to resolve it."
            )

        drafts.append({
            "invoice": invoice["invoice"],
            "customer": invoice["customer"],
            "days_overdue": days,
            "balance": invoice["balance"],
            "subject": f"Payment follow-up: invoice {invoice['invoice']}",
            "body": (
                f"Hello,\n\n{opening}\n\n"
                f"Invoice: {invoice['invoice']}\n"
                f"Amount outstanding: ${invoice['balance']:,.2f}\n"
                f"Due date: {invoice['due_date']}\n\n"
                f"{request}\n\nThank you."
            ),
            "review_required": True,
        })
    return drafts
