"""Step 2.4 Book Aggregate のテスト。"""

from __future__ import annotations

import pytest
from library.book import Book
from library.errors import BookNotAvailableError, CannotReturnError
from library.value_objects import BookId, MemberId


def make_book(title: str = "Clean Architecture") -> Book:
    return Book(id=BookId.new(), title=title)


def test_new_book_is_available() -> None:
    b = make_book()
    assert b.is_available is True
    assert b.borrowed_by is None


def test_lend_to_makes_unavailable() -> None:
    b = make_book()
    member_id = MemberId.new()
    b.lend_to(member_id)

    assert b.is_available is False
    assert b.borrowed_by == member_id


def test_cannot_lend_when_already_borrowed() -> None:
    b = make_book()
    b.lend_to(MemberId.new())
    with pytest.raises(BookNotAvailableError):
        b.lend_to(MemberId.new())


def test_return_makes_available() -> None:
    b = make_book()
    member_id = MemberId.new()
    b.lend_to(member_id)

    b.return_from(member_id)
    assert b.is_available is True


def test_cannot_return_when_not_borrowed() -> None:
    b = make_book()
    with pytest.raises(CannotReturnError):
        b.return_from(MemberId.new())


def test_cannot_return_by_different_member() -> None:
    b = make_book()
    borrower = MemberId.new()
    intruder = MemberId.new()
    b.lend_to(borrower)
    with pytest.raises(CannotReturnError):
        b.return_from(intruder)
