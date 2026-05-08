"""Step 2.4 / 2.7 Loan Aggregate + Factory のテスト。"""

from __future__ import annotations

from datetime import date

import pytest
from library.errors import CannotReturnError
from library.events import BookReturned
from library.loan import Loan, LoanWindow
from library.value_objects import BookId, LoanPeriod, MemberId, Money


class TestLoanWindow:
    def test_valid(self) -> None:
        w = LoanWindow(borrowed_at=date(2026, 5, 1), due_at=date(2026, 5, 15))
        assert w.days_overdue(date(2026, 5, 10)) == 0
        assert w.days_overdue(date(2026, 5, 20)) == 5

    def test_due_before_borrowed_rejected(self) -> None:
        with pytest.raises(ValueError):
            LoanWindow(borrowed_at=date(2026, 5, 10), due_at=date(2026, 5, 1))

    def test_is_overdue_at(self) -> None:
        w = LoanWindow(borrowed_at=date(2026, 5, 1), due_at=date(2026, 5, 15))
        assert w.is_overdue_at(date(2026, 5, 14)) is False
        assert w.is_overdue_at(date(2026, 5, 15)) is False  # 同日は延滞ではない
        assert w.is_overdue_at(date(2026, 5, 16)) is True


class TestLoanFactory:
    def test_issue_creates_loan_with_default_period(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
        )
        assert loan.window.borrowed_at == date(2026, 5, 1)
        assert loan.window.due_at == date(2026, 5, 15)  # 14 日後
        assert loan.is_returned is False

    def test_issue_with_custom_period(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
            period=LoanPeriod(days=7),
        )
        assert loan.window.due_at == date(2026, 5, 8)


class TestLoanReturn:
    def test_return_within_period_no_fine(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
        )
        event = loan.return_at(date(2026, 5, 10), fine_per_day=Money(yen=100))

        assert isinstance(event, BookReturned)
        assert event.fine == Money.zero()
        assert loan.is_returned is True

    def test_return_overdue_fine(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
        )
        # due_at = 5/15, return on 5/20 = 5 日延滞
        event = loan.return_at(date(2026, 5, 20), fine_per_day=Money(yen=100))
        assert event.fine == Money(yen=500)

    def test_cannot_return_twice(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
        )
        loan.return_at(date(2026, 5, 10), Money(yen=100))
        with pytest.raises(CannotReturnError):
            loan.return_at(date(2026, 5, 11), Money(yen=100))

    def test_cannot_return_before_borrowed(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 10),
        )
        with pytest.raises(CannotReturnError):
            loan.return_at(date(2026, 5, 1), Money(yen=100))

    def test_pull_events_drains(self) -> None:
        loan = Loan.issue(
            member_id=MemberId.new(),
            book_id=BookId.new(),
            today=date(2026, 5, 1),
        )
        loan.return_at(date(2026, 5, 10), Money(yen=100))
        assert len(loan.pull_events()) == 1
        assert loan.pull_events() == []
