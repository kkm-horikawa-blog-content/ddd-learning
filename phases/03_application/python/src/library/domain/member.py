"""Step 2.1 / 2.4 / 2.5 Member Aggregate

Member は Aggregate Root。
不変条件:
  - active_loan_ids の数 <= MAX_ACTIVE_LOANS (=3)
  - is_overdue=True のとき新規貸出不可
  - active_loan_ids に重複なし

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- set[LoanId] / frozenset[LoanId]:
    set は重複を許さないコレクション。add / remove が O(1) で速い。
    「active な貸出 ID の集合」のように「重複が無い・順序に意味が無い」ものに最適。
    frozenset は不変版の set。外向き property で frozenset に変換することで、
    呼び出し側が誤って add / remove して内部状態を壊すのを防いでいる。

- クラス属性 (MAX_ACTIVE_LOANS = 3):
    __init__ の外、クラス直下に書いた変数は「全インスタンスで共有される定数」になる。
    `Member.MAX_ACTIVE_LOANS` でクラスから直接アクセスもできる。
    定数をクラスの責務として閉じ込めるための慣用句。

- `set(x) if x else set()`:
    引数 (active_loan_ids) が None や空集合 / 空リストならまっさらな set を作り、
    そうでなければコピーを作る。「ミュータブルなデフォルト引数」は Python のよくある罠で、
    `def __init__(self, ..., x: set = set())` と書くと全インスタンスで同じ set を共有してしまう。
    だから「デフォルトは None にして、中で空 set を作る」のが定石。

- `<class> | None`:
    Python 3.10+ の Union 型構文。古い書き方は `Optional[<class>]`。
    どちらも「<class> または None」の意味。
------------------------------------------------------------------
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

    # クラス属性 = 「全 Member 共通の不変条件パラメータ」。ドメインルールがクラスに閉じている
    MAX_ACTIVE_LOANS = 3

    def __init__(
        self,
        id: MemberId,
        name: str,
        active_loan_ids: set[LoanId] | None = None,
        is_overdue: bool = False,
    ) -> None:
        # Fail Fast: 不正な状態の Member を作らせない
        if not name:
            raise ValueError("member name cannot be empty")
        self._id = id
        self._name = name
        # ミュータブルなデフォルト引数の罠を避けつつ、コピーで防御的に保持
        self._active_loan_ids: set[LoanId] = (
            set(active_loan_ids) if active_loan_ids else set()
        )
        self._is_overdue = is_overdue
        # Domain Event を貯めるバッファ。外からは pull_events() でしか取り出させない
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
        # 外には不変版 (frozenset) を返す。
        # `member.active_loan_ids.add(...)` のような書き換えを禁止する防御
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
        """貯まったイベントを取り出す。pull すると Aggregate 内からは消える。

        Python 知識補足:
        - 一度参照を別名 (events) に逃がしてから空リストに置き換えるイディオム。
          こうしておくと「呼び出し側のリストと内部の self._pending_events が
          別物になる」ので、以降に新しいイベントが溜まっても整合性が崩れない。
        - 同じ目的は `events, self._pending_events = self._pending_events, []`
          (タプル代入) でも書ける。好みの問題。
        """
        events = self._pending_events
        self._pending_events = []
        return events
