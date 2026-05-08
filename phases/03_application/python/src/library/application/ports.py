"""Step 3.2 Repository (Port) + 3.3 UnitOfWork + その他の Port

Application 層に置く抽象。Infrastructure 層がこれらを実装する。
ここに具象（DB / HTTP クライアント / Celery）は登場してはいけない。
"""

from __future__ import annotations

from datetime import date
from types import TracebackType
from typing import Protocol

from library.domain.book import Book
from library.domain.loan import Loan
from library.domain.member import Member
from library.domain.value_objects import BookId, LoanId, MemberId

# --- Step 3.2 Repository (Aggregate Root ごとに 1 つ) ---


class MemberNotFoundError(Exception):
    """Application 層エラー。Domain ではなく境界での失敗を表す。"""


class BookNotFoundError(Exception): ...


class LoanNotFoundError(Exception): ...


class MemberRepository(Protocol):
    def get(self, member_id: MemberId) -> Member: ...
    def save(self, member: Member) -> None: ...


class BookRepository(Protocol):
    def get(self, book_id: BookId) -> Book: ...
    def save(self, book: Book) -> None: ...


class LoanRepository(Protocol):
    def get(self, loan_id: LoanId) -> Loan: ...
    def save(self, loan: Loan) -> None: ...
    def find_active_by_member_and_book(
        self, member_id: MemberId, book_id: BookId
    ) -> Loan: ...


# --- Step 3.3 Unit of Work ---


class UnitOfWork(Protocol):
    """複数 Repository 操作を 1 トランザクションに束ねる境界。

    Python の context manager として実装：
        with uow:
            ...
            uow.commit()
        # commit せず with を抜けると rollback
    """

    def __enter__(self) -> UnitOfWork: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...


# --- 副次的な Port ---


class Clock(Protocol):
    """現在日時の取得を抽象化。テストで FixedClock に差し替えるため。"""

    def today(self) -> date: ...


class EventBus(Protocol):
    """Domain Event の配信先。In-Process でもメッセージブローカでも実装できる。"""

    def publish(self, event: object) -> None: ...
    def publish_all(self, events: list[object]) -> None: ...
