"""Tests for accounts-receivable-tracker v0.1.0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from accounts_receivable_tracker import (
    build_ar,
    check_ar,
    draft_ar_commentary,
    draft_invoice_follow_ups,
)
from accounts_receivable_tracker.cli import EXAMPLE_AS_OF, _example_invoices, main


def _example_ar():
    return build_ar(_example_invoices(), EXAMPLE_AS_OF)


def test_example_totals_paid_invoice_excluded():
    ar = _example_ar()
    assert ar["total_outstanding"] == 200000.0
    assert ar["total_overdue"] == 142000.0
    assert ar["overdue_pct"] == 71.0
    assert ar["total_invoiced"] == 242000.0


def test_aging_buckets_add_up():
    ar = _example_ar()
    assert ar["buckets"] == {
        "current": 58000.0, "1-30": 45000.0, "31-60": 20000.0,
        "61-90": 17000.0, "90+": 60000.0,
    }
    assert round(sum(ar["buckets"].values()), 2) == 200000.0


def test_dso_is_100_days():
    ar = _example_ar()
    assert ar["period_days"] == 121
    assert ar["dso_days"] == 100.0


def test_largest_and_oldest_overdue_are_inv_103():
    ar = _example_ar()
    check = check_ar(ar)
    assert check["largest_overdue_invoice"] == "INV-103"
    assert check["largest_overdue_customer"] == "Acme Corp"
    assert check["largest_overdue_balance"] == 60000.0
    assert check["oldest_overdue_invoice"] == "INV-103"
    assert check["oldest_overdue_days"] == 91


def test_chase_list_ranked_by_balance():
    ar = _example_ar()
    assert [i["invoice"] for i in ar["chase_list"]] == [
        "INV-103", "INV-101", "INV-102", "INV-107",
    ]


def test_due_soon_next_14_days():
    ar = _example_ar()
    assert ar["due_soon_14d_total"] == 58000.0
    assert {i["invoice"] for i in ar["due_soon_14d"]} == {"INV-104", "INV-106"}


def test_customer_totals():
    ar = _example_ar()
    assert ar["customer_totals"] == {
        "Acme Corp": 105000.0, "Beta LLC": 50000.0,
        "Gamma Inc": 28000.0, "Epsilon Ltd": 17000.0,
    }


def test_rejects_payment_above_amount():
    try:
        build_ar([{
            "invoice": "INV-1", "customer": "X",
            "issue_date": "2026-11-01", "due_date": "2026-12-01",
            "amount": 1000, "paid": 1500,
        }], "2026-11-30")
    except ValueError as e:
        assert "paid" in str(e)
    else:
        raise AssertionError("Expected ValueError for paid > amount")


def test_commentary_repeats_real_numbers_and_requires_human_review():
    ar = _example_ar()
    text = draft_ar_commentary(ar)
    assert "$200,000" in text
    assert "$142,000" in text
    assert "100.0 days" in text
    assert "INV-103" in text
    assert "Human review required" in text


def test_follow_ups_use_open_balance_and_escalate_by_days_overdue():
    ar = build_ar([
        {"invoice": "INV-1", "customer": "Acme", "issue_date": "2026-01-01",
         "due_date": "2026-11-20", "amount": 100, "paid": 25},
        {"invoice": "INV-2", "customer": "Beta", "issue_date": "2026-01-01",
         "due_date": "2026-10-10", "amount": 200, "paid": 0},
        {"invoice": "INV-3", "customer": "Gamma", "issue_date": "2026-01-01",
         "due_date": "2026-08-01", "amount": 300, "paid": 300},
        {"invoice": "INV-4", "customer": "Delta", "issue_date": "2026-01-01",
         "due_date": "2026-12-01", "amount": 400, "paid": 0},
    ], "2026-12-01")

    drafts = draft_invoice_follow_ups(ar)

    assert [draft["invoice"] for draft in drafts] == ["INV-2", "INV-1"]
    assert drafts[0]["balance"] == 200.0
    assert "confirm its payment status and expected payment date" in drafts[0]["body"]
    assert "$75.00" in drafts[1]["body"]
    assert drafts[1]["review_required"] is True


def test_follow_ups_cli_flag_prints_reviewable_drafts(capsys):
    assert main(["--example", "--follow-ups"]) == 0
    output = capsys.readouterr().out
    assert "Invoice follow-up drafts" in output
    assert "Payment follow-up: invoice INV-103" in output
    assert "verify payment status before sending" in output


def test_cli_example_runs():
    assert main(["--example"]) == 0
