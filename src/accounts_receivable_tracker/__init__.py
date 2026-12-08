"""Accounts Receivable Tracker — small, auditable AR tracking.

Turn an invoice list into the picture a CFO actually needs: aging
buckets, how much is overdue and by whom, DSO, a ranked collections
chase list, and the cash expected in the next 14 days. Built for
fractional CFOs and founders who need to know exactly who owes what,
how late it is, and who to call first.

No API keys, no network calls, no black box. Every number can be
traced back to its inputs, and every draft summary is marked for
human review before it goes to a board, investor, or lender.
"""

from .aging import BUCKETS, build_ar, check_ar
from .commentary import draft_ar_commentary
from .follow_up import draft_invoice_follow_ups

__all__ = [
    "BUCKETS",
    "build_ar",
    "check_ar",
    "draft_ar_commentary",
    "draft_invoice_follow_ups",
]

__version__ = "0.1.0"
