"""Step 3.2 Repository の In-Memory 実装。

Phase 4 で SQLite/Postgres 実装に置き換えても、Application 層は無変更で動く。
それが Port & Adapter 設計の証明。
"""

from __future__ import annotations

from library.application.ports import (
    BookNotFoundError,
    BookRepository,
    LoanNotFoundError,
    LoanRepository,
    MemberNotFoundError,
    MemberRepository,
)
from library.domain.book import Book
from library.domain.loan import Loan
from library.domain.member import Member
from library.domain.value_objects import BookId, LoanId, MemberId


class InMemoryMemberRepository(MemberRepository):
    def __init__(self) -> None:
        self._store: dict[MemberId, Member] = {}

    def get(self, member_id: MemberId) -> Member:
        if member_id not in self._store:
            raise MemberNotFoundError(str(member_id))
        return self._store[member_id]

    def save(self, member: Member) -> None:
        self._store[member.id] = member


class InMemoryBookRepository(BookRepository):
    def __init__(self) -> None:
        self._store: dict[BookId, Book] = {}

    def get(self, book_id: BookId) -> Book:
        if book_id not in self._store:
            raise BookNotFoundError(str(book_id))
        return self._store[book_id]

    def save(self, book: Book) -> None:
        self._store[book.id] = book


class InMemoryLoanRepository(LoanRepository):
    def __init__(self) -> None:
        self._store: dict[LoanId, Loan] = {}

    def get(self, loan_id: LoanId) -> Loan:
        if loan_id not in self._store:
            raise LoanNotFoundError(str(loan_id))
        return self._store[loan_id]

    def save(self, loan: Loan) -> None:
        self._store[loan.id] = loan

    def find_active_by_member_and_book(
        self, member_id: MemberId, book_id: BookId
    ) -> Loan:
        for loan in self._store.values():
            if (
                loan.member_id == member_id
                and loan.book_id == book_id
                and not loan.is_returned
            ):
                return loan
        raise LoanNotFoundError(f"active loan: {member_id} / {book_id}")
