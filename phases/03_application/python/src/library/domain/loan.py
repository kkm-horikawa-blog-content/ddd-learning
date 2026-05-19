"""Step 2.1 / 2.4 / 2.5 / 2.7 Loan Aggregate + Factory

Loan は Aggregate Root。
不変条件:
  - due_at > borrowed_at
  - returned_at は borrowed_at 以降
  - 一度返却したら状態は不変

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- VO (LoanWindow) と Entity (Loan) が同居する例:
    LoanWindow は「貸出日 + 返却期限」のセットで値そのものに意味がある (= VO)。
    Loan は「ID で同一性を持つ貸出記録」(= Entity)。
    同じファイルに置いてもよいが、責務はきっちり分かれている。

- @classmethod としての Factory (Loan.issue):
    インスタンス生成の中で「ID 発番 + 期間計算 + 不変条件チェック」をまとめて行う。
    呼び出し側は `Loan(id=..., member_id=..., ...)` のような長い引数列を組まずに済む。
    DDD の Factory パターン (Step 2.7) の代表的な実装形。

- Money.multiply(days_over):
    金額 × 数量 を VO のメソッドとして実装。
    呼び出し側で `fine_per_day.yen * days_over` を計算してまた Money に詰め直す、
    のような Primitive Obsession を避けるための作法。
------------------------------------------------------------------
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from library.domain.errors import CannotReturnError
from library.domain.events import BookReturned
from library.domain.value_objects import BookId, LoanId, LoanPeriod, MemberId, Money


@dataclass(frozen=True)
class LoanWindow:
    """貸出日と返却期限の組。Value Object。"""

    borrowed_at: date
    due_at: date

    def __post_init__(self) -> None:
        if self.due_at <= self.borrowed_at:
            raise ValueError("due_at must be after borrowed_at")

    def is_overdue_at(self, today: date) -> bool:
        return today > self.due_at

    def days_overdue(self, today: date) -> int:
        if not self.is_overdue_at(today):
            return 0
        return (today - self.due_at).days


class Loan:
    """貸出記録 Aggregate Root。"""

    def __init__(
        self,
        id: LoanId,
        member_id: MemberId,
        book_id: BookId,
        window: LoanWindow,
        returned_at: date | None = None,
    ) -> None:
        self._id = id
        self._member_id = member_id
        self._book_id = book_id
        self._window = window
        self._returned_at = returned_at
        self._pending_events: list[object] = []

    # --- Step 2.7 Factory (class method) ---

    @classmethod
    def issue(
        cls,
        member_id: MemberId,
        book_id: BookId,
        today: date,
        period: LoanPeriod | None = None,
    ) -> Loan:
        """新しい貸出を発行する Factory メソッド。
        LoanId の発番、貸出窓の構築（borrowed_at + 期間）をここで責務として持つ。
        """
        period = period or LoanPeriod.default()
        window = LoanWindow(
            borrowed_at=today,
            due_at=today + timedelta(days=period.days),
        )
        return cls(
            id=LoanId.new(),
            member_id=member_id,
            book_id=book_id,
            window=window,
            returned_at=None,
        )

    # --- 読み取り ---

    @property
    def id(self) -> LoanId:
        return self._id

    @property
    def member_id(self) -> MemberId:
        return self._member_id

    @property
    def book_id(self) -> BookId:
        return self._book_id

    @property
    def window(self) -> LoanWindow:
        return self._window

    @property
    def returned_at(self) -> date | None:
        return self._returned_at

    @property
    def is_returned(self) -> bool:
        return self._returned_at is not None

    def is_overdue_at(self, today: date) -> bool:
        if self.is_returned:
            return False
        return self._window.is_overdue_at(today)

    # --- 同一性 ---

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Loan):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    # --- 振る舞い ---

    def return_at(self, today: date, fine_per_day: Money) -> BookReturned:
        """返却処理。延滞料は引数で受け取る（料金体系の決定は Loan の責務ではない）。
        ただし日数 × 単価の計算は Loan 内で行う（自分の窓を知っているのは自分だけ）。
        """
        if self.is_returned:
            raise CannotReturnError(f"loan {self._id} already returned")
        if today < self._window.borrowed_at:
            raise CannotReturnError(
                f"return date {today} is before borrowed_at {self._window.borrowed_at}"
            )

        days_over = self._window.days_overdue(today)
        fine = fine_per_day.multiply(days_over)
        self._returned_at = today

        event = BookReturned(
            member_id=self._member_id,
            book_id=self._book_id,
            loan_id=self._id,
            returned_at=today,
            fine=fine,
        )
        self._pending_events.append(event)
        return event

    def pull_events(self) -> list[object]:
        events = self._pending_events
        self._pending_events = []
        return events
