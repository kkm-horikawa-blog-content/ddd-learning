"""Step 2.1 / 2.4 / 2.5 Member Aggregate

Member は Aggregate Root。
不変条件:
  - active_loan_ids の数 <= MAX_ACTIVE_LOANS (=3)
  - is_overdue=True のとき新規貸出不可
  - active_loan_ids に重複なし
"""

from __future__ import annotations

from datetime import date

from library.domain.errors import CannotBorrowError
from library.domain.events import (
    BookBorrowed,
    MemberBecameOverdue,
    MemberOverdueResolved,
)
from library.domain.value_objects import BookId, LoanId, LoanPeriod, MemberId


class Member:
    """会員 Aggregate Root。"""

    MAX_ACTIVE_LOANS = 3

    def __init__(
        self,
        id: MemberId,
        name: str,
        active_loan_ids: set[LoanId] | None = None,
        is_overdue: bool = False,
    ) -> None:
        if not name:
            raise ValueError("member name cannot be empty")
        self._id = id
        self._name = name
        self._active_loan_ids: set[LoanId] = (
            set(active_loan_ids) if active_loan_ids else set()
        )
        self._is_overdue = is_overdue
        self._pending_events: list[object] = []

    # --- 読み取り (property で外には書き換え不可を表現) ---

    @property
    def id(self) -> MemberId:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def active_loan_ids(self) -> frozenset[LoanId]:
        return frozenset(self._active_loan_ids)

    @property
    def active_loans_count(self) -> int:
        return len(self._active_loan_ids)

    @property
    def is_overdue(self) -> bool:
        return self._is_overdue

    # --- 同一性 (Step 2.1) ---

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Member):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    def __repr__(self) -> str:
        return f"Member(id={self._id}, name={self._name!r})"

    # --- 振る舞い (Step 2.4: 不変条件は Aggregate 内で守る) ---

    def can_borrow(self) -> bool:
        """単純な可否判定。Tell, Don't Ask の主張対象。"""
        return (
            not self._is_overdue and len(self._active_loan_ids) < self.MAX_ACTIVE_LOANS
        )

    def borrow(
        self,
        book_id: BookId,
        loan_id: LoanId,
        today: date,
        period: LoanPeriod | None = None,
    ) -> BookBorrowed:
        """貸出を記録する。
        不変条件を守りつつ、状態変更と Domain Event 生成を行う。
        Book 側の可用性は Book Aggregate 側で別途チェックされる。
        """
        if self._is_overdue:
            raise CannotBorrowError(f"member is overdue: {self._id}")
        if len(self._active_loan_ids) >= self.MAX_ACTIVE_LOANS:
            raise CannotBorrowError(
                f"member has max active loans ({self.MAX_ACTIVE_LOANS}): {self._id}"
            )
        if loan_id in self._active_loan_ids:
            raise CannotBorrowError(f"duplicate loan id: {loan_id}")

        period = period or LoanPeriod.default()
        from datetime import timedelta

        due_at = today + timedelta(days=period.days)

        self._active_loan_ids.add(loan_id)
        event = BookBorrowed(
            member_id=self._id,
            book_id=book_id,
            loan_id=loan_id,
            borrowed_at=today,
            due_at=due_at,
        )
        self._pending_events.append(event)
        return event

    def record_return(self, loan_id: LoanId) -> None:
        """貸出 ID を active から外す。
        Loan 側の状態遷移は Loan Aggregate が行う。Member 側は集合の更新のみ。
        """
        if loan_id not in self._active_loan_ids:
            # 外れているのは異常ではない（idempotent）
            return
        self._active_loan_ids.remove(loan_id)

    def mark_overdue(self, today: date) -> MemberBecameOverdue | None:
        """延滞状態にする。冪等。"""
        if self._is_overdue:
            return None
        self._is_overdue = True
        event = MemberBecameOverdue(member_id=self._id, occurred_at=today)
        self._pending_events.append(event)
        return event

    def resolve_overdue(self, today: date) -> MemberOverdueResolved | None:
        """延滞状態を解消する。冪等。"""
        if not self._is_overdue:
            return None
        self._is_overdue = False
        event = MemberOverdueResolved(member_id=self._id, occurred_at=today)
        self._pending_events.append(event)
        return event

    # --- Domain Event の取り出し (Step 2.6) ---

    def pull_events(self) -> list[object]:
        """貯まったイベントを取り出す。pull すると Aggregate 内からは消える。"""
        events = self._pending_events
        self._pending_events = []
        return events
