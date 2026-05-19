"""Step 2.3 Domain Service + Step 2.8 Specification

Domain Service: 特定の Entity / VO に置くと不自然なドメインルール。
Specification: ルールを値として持ち回り、合成可能にする。

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- class X[T]:
    Python 3.12+ の新しいジェネリクス構文。`Specification[T]` のように使うと、
    呼び出し側で `Specification[Member]` のように T が確定する。
    3.11 以前は `TypeVar` + `Generic[T]` を継承する書き方が必要だった。

- Specification を Protocol として書く理由:
    「ルールを値として持ち回って合成する」のが Specification パターンの肝。
    継承ではなく Protocol で書くことで、外部のクラスを後から
    「実は Specification として使える」と認められるようになる (= 拡張に開いている)。

- AndSpec / OrSpec / NotSpec は Composite パターン:
    既存の Specification インスタンスを組み合わせて新しい Specification を作る。
    `AndSpec(CanBorrowSpec(), HasMembershipFeeSpec())` のように積み重ねていけるので、
    複雑なドメインルールでも文章のように読める。
------------------------------------------------------------------
"""

from __future__ import annotations

from typing import Protocol

from library.domain.book import Book
from library.domain.member import Member
from library.domain.value_objects import Money

# --- Step 2.3 Domain Service ---


class OverdueFineCalculator:
    """延滞料金の計算ロジック。
    料金単価をどう決めるか（会員ランク・キャンペーン・休館日除外など）の余地を残すため、
    Loan 内ではなく外に出している。
    Stateless。
    """

    def __init__(self, fine_per_day: Money) -> None:
        self._fine_per_day = fine_per_day

    @property
    def fine_per_day(self) -> Money:
        return self._fine_per_day

    @classmethod
    def default(cls) -> OverdueFineCalculator:
        return cls(fine_per_day=Money(yen=100))


# --- Step 2.8 Specification ---


class Specification[T](Protocol):
    """仕様（条件）を値として表現する Protocol。

    Python 3.12+ の type parameter syntax を使用。
    """

    def is_satisfied_by(self, candidate: T) -> bool: ...


class CanBorrowSpec:
    """会員 + 本のペアが「貸出可能」かを判定する Specification。

    Member.can_borrow() でも単独判定はできるが、
    Book との組み合わせで判断するのは Specification が自然。
    複雑なルール（キャンペーン期間中は別、特定書籍は会員ランク制限など）の拡張余地を残す。
    """

    def is_satisfied_by(self, candidate: tuple[Member, Book]) -> bool:
        member, book = candidate
        return member.can_borrow() and book.is_available


class AndSpec[T]:
    """2 つの Specification を AND で合成する。"""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self._left = left
        self._right = right

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._left.is_satisfied_by(candidate) and self._right.is_satisfied_by(
            candidate
        )


class OrSpec[T]:
    """2 つの Specification を OR で合成する。"""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self._left = left
        self._right = right

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._left.is_satisfied_by(candidate) or self._right.is_satisfied_by(
            candidate
        )


class NotSpec[T]:
    """Specification を否定する。"""

    def __init__(self, inner: Specification[T]) -> None:
        self._inner = inner

    def is_satisfied_by(self, candidate: T) -> bool:
        return not self._inner.is_satisfied_by(candidate)
