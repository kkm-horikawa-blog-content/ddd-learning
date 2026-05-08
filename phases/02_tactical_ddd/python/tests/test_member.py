"""Step 2.1 / 2.4 / 2.5 Member Aggregate のテスト。"""

from __future__ import annotations

from datetime import date

import pytest
from library.errors import CannotBorrowError
from library.events import BookBorrowed, MemberBecameOverdue, MemberOverdueResolved
from library.member import Member
from library.value_objects import BookId, LoanId, MemberId


def make_member(name: str = "Alice") -> Member:
    return Member(id=MemberId.new(), name=name)


class TestMemberIdentity:
    def test_equal_by_id_only(self) -> None:
        mid = MemberId(value="m-001")
        a = Member(id=mid, name="Alice")
        b = Member(id=mid, name="Bob")  # 名前違うが ID 同じ
        assert a == b
        assert hash(a) == hash(b)


class TestMemberBorrow:
    def test_can_borrow_when_no_loans(self) -> None:
        m = make_member()
        assert m.can_borrow() is True

    def test_borrow_records_event_and_state(self) -> None:
        m = make_member()
        loan_id = LoanId.new()
        book_id = BookId.new()

        event = m.borrow(book_id, loan_id, today=date(2026, 5, 8))

        assert isinstance(event, BookBorrowed)
        assert event.member_id == m.id
        assert event.book_id == book_id
        assert event.loan_id == loan_id
        assert event.borrowed_at == date(2026, 5, 8)
        assert event.due_at == date(2026, 5, 22)  # 14 日後
        assert m.active_loans_count == 1
        assert loan_id in m.active_loan_ids

    def test_cannot_borrow_when_overdue(self) -> None:
        m = make_member()
        m.mark_overdue(today=date(2026, 5, 1))

        with pytest.raises(CannotBorrowError, match="overdue"):
            m.borrow(BookId.new(), LoanId.new(), today=date(2026, 5, 8))

    def test_cannot_borrow_at_max_loans(self) -> None:
        m = make_member()
        for _ in range(3):
            m.borrow(BookId.new(), LoanId.new(), today=date(2026, 5, 8))
        assert m.can_borrow() is False
        with pytest.raises(CannotBorrowError, match="max"):
            m.borrow(BookId.new(), LoanId.new(), today=date(2026, 5, 8))

    def test_duplicate_loan_id_rejected(self) -> None:
        m = make_member()
        loan_id = LoanId.new()
        m.borrow(BookId.new(), loan_id, today=date(2026, 5, 8))
        with pytest.raises(CannotBorrowError, match="duplicate"):
            m.borrow(BookId.new(), loan_id, today=date(2026, 5, 8))


class TestMemberReturn:
    def test_record_return_removes_from_active(self) -> None:
        m = make_member()
        loan_id = LoanId.new()
        m.borrow(BookId.new(), loan_id, today=date(2026, 5, 8))
        assert m.active_loans_count == 1

        m.record_return(loan_id)
        assert m.active_loans_count == 0

    def test_record_return_idempotent(self) -> None:
        m = make_member()
        m.record_return(LoanId.new())  # 何もしない
        assert m.active_loans_count == 0


class TestMemberOverdue:
    def test_mark_overdue_emits_event(self) -> None:
        m = make_member()
        e = m.mark_overdue(today=date(2026, 5, 1))
        assert isinstance(e, MemberBecameOverdue)
        assert m.is_overdue is True

    def test_mark_overdue_idempotent(self) -> None:
        m = make_member()
        m.mark_overdue(today=date(2026, 5, 1))
        assert m.mark_overdue(today=date(2026, 5, 2)) is None

    def test_resolve_overdue_emits_event(self) -> None:
        m = make_member()
        m.mark_overdue(today=date(2026, 5, 1))
        e = m.resolve_overdue(today=date(2026, 5, 10))
        assert isinstance(e, MemberOverdueResolved)
        assert m.is_overdue is False


class TestMemberPullEvents:
    def test_pull_events_drains(self) -> None:
        m = make_member()
        m.borrow(BookId.new(), LoanId.new(), today=date(2026, 5, 8))
        m.mark_overdue(today=date(2026, 5, 9))

        events = m.pull_events()
        assert len(events) == 2
        assert m.pull_events() == []  # 2 回目は空
