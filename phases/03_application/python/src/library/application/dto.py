"""Step 3.5 DTO と Boundary

Use Case の入出力。Entity / Aggregate を境界の外に漏らさないための翻訳層。
すべて frozen=True で不変、振る舞いを持たない純粋なデータ。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

# --- Register Member ---


@dataclass(frozen=True)
class RegisterMemberCommand:
    name: str


@dataclass(frozen=True)
class RegisterMemberResult:
    member_id: str
    name: str


# --- Register Book ---


@dataclass(frozen=True)
class RegisterBookCommand:
    title: str


@dataclass(frozen=True)
class RegisterBookResult:
    book_id: str
    title: str


# --- Borrow Book ---


@dataclass(frozen=True)
class BorrowBookCommand:
    member_id: str
    book_id: str


@dataclass(frozen=True)
class BorrowBookResult:
    loan_id: str
    member_id: str
    book_id: str
    borrowed_at: date
    due_at: date


# --- Return Book ---


@dataclass(frozen=True)
class ReturnBookCommand:
    member_id: str
    book_id: str


@dataclass(frozen=True)
class ReturnBookResult:
    loan_id: str
    returned_at: date
    fine_yen: int
