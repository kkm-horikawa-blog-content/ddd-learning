"""Step 2.3 / 2.8 Domain Service + Specification のテスト。"""

from __future__ import annotations

from datetime import date

from library.book import Book
from library.member import Member
from library.services import (
    AndSpec,
    CanBorrowSpec,
    NotSpec,
    OrSpec,
    OverdueFineCalculator,
)
from library.value_objects import BookId, LoanId, MemberId, Money


def test_overdue_fine_calculator_default() -> None:
    calc = OverdueFineCalculator.default()
    assert calc.fine_per_day == Money(yen=100)


def test_overdue_fine_calculator_custom() -> None:
    calc = OverdueFineCalculator(fine_per_day=Money(yen=50))
    assert calc.fine_per_day == Money(yen=50)


class TestCanBorrowSpec:
    def _make_pair(
        self,
        is_overdue: bool = False,
        loans: int = 0,
        book_borrowed_by: MemberId | None = None,
    ) -> tuple[Member, Book]:
        m = Member(id=MemberId.new(), name="Alice", is_overdue=is_overdue)
        for _ in range(loans):
            m.borrow(BookId.new(), LoanId.new(), today=date(2026, 5, 1))
        b = Book(id=BookId.new(), title="x", borrowed_by=book_borrowed_by)
        return m, b

    def test_satisfies_when_member_ok_and_book_available(self) -> None:
        spec = CanBorrowSpec()
        assert spec.is_satisfied_by(self._make_pair()) is True

    def test_fails_when_member_overdue(self) -> None:
        assert (
            CanBorrowSpec().is_satisfied_by(self._make_pair(is_overdue=True)) is False
        )

    def test_fails_when_book_borrowed(self) -> None:
        assert (
            CanBorrowSpec().is_satisfied_by(
                self._make_pair(book_borrowed_by=MemberId.new())
            )
            is False
        )

    def test_fails_when_member_at_max(self) -> None:
        assert CanBorrowSpec().is_satisfied_by(self._make_pair(loans=3)) is False


class TestSpecCombinators:
    class _AlwaysTrue:
        def is_satisfied_by(self, c: object) -> bool:
            return True

    class _AlwaysFalse:
        def is_satisfied_by(self, c: object) -> bool:
            return False

    def test_and(self) -> None:
        T = self._AlwaysTrue()
        F = self._AlwaysFalse()
        assert AndSpec(T, T).is_satisfied_by(None) is True
        assert AndSpec(T, F).is_satisfied_by(None) is False

    def test_or(self) -> None:
        T = self._AlwaysTrue()
        F = self._AlwaysFalse()
        assert OrSpec(F, T).is_satisfied_by(None) is True
        assert OrSpec(F, F).is_satisfied_by(None) is False

    def test_not(self) -> None:
        T = self._AlwaysTrue()
        assert NotSpec(T).is_satisfied_by(None) is False
