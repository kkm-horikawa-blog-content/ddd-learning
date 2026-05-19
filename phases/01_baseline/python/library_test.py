"""Phase 1: 悪い実装でも機能テストは緑になる。
これが "緑 = 良い設計" ではないことの証拠になる。

Python 学習者向けメモ — pytest fixture:
- `@pytest.fixture` でテスト前後の共通処理を関数として定義できる
- `autouse=True` を付けると、明示的に引数で受け取らなくても自動で全テストに適用される
- ここでは各テストの直前にグローバル状態をリセットしている。
  「テスト間で状態を共有しない」のは pytest の鉄則 (Phase 2 以降では
  そもそもグローバル状態を使わない設計に変える)
"""

from __future__ import annotations

from datetime import date

import pytest
from library import (
    LOAN_PERIOD_DAYS,
    OVERDUE_FINE_PER_DAY,
    _reset_all,
    borrow_book,
    register_book,
    register_member,
    return_book,
)


@pytest.fixture(autouse=True)
def _reset() -> None:
    _reset_all()


def test_borrow_book_happy_path() -> None:
    register_member("m1", "Alice")
    register_book("b1", "Clean Architecture")

    loan = borrow_book("m1", "b1", today=date(2026, 5, 8))

    assert loan["member_id"] == "m1"
    assert loan["book_id"] == "b1"
    assert loan["borrowed_at"] == date(2026, 5, 8)
    assert loan["due_at"] == date(2026, 5, 8 + LOAN_PERIOD_DAYS)


def test_cannot_borrow_unavailable_book() -> None:
    register_member("m1", "Alice")
    register_member("m2", "Bob")
    register_book("b1", "Clean Architecture")

    borrow_book("m1", "b1", today=date(2026, 5, 8))
    with pytest.raises(ValueError, match="not available"):
        borrow_book("m2", "b1", today=date(2026, 5, 8))


def test_cannot_borrow_over_limit() -> None:
    register_member("m1", "Alice")
    for i in range(4):
        register_book(f"b{i}", f"book {i}")

    borrow_book("m1", "b0")
    borrow_book("m1", "b1")
    borrow_book("m1", "b2")
    with pytest.raises(ValueError, match="max loans"):
        borrow_book("m1", "b3")


def test_return_no_fine() -> None:
    register_member("m1", "Alice")
    register_book("b1", "DDD")
    borrow_book("m1", "b1", today=date(2026, 5, 1))

    fine = return_book("m1", "b1", today=date(2026, 5, 10))
    assert fine == 0


def test_return_with_overdue_fine() -> None:
    register_member("m1", "Alice")
    register_book("b1", "DDD")
    borrow_book("m1", "b1", today=date(2026, 5, 1))

    # due_at = 5/15, return on 5/20 = 5 日延滞
    fine = return_book("m1", "b1", today=date(2026, 5, 20))
    assert fine == 5 * OVERDUE_FINE_PER_DAY


def test_overdue_member_cannot_borrow_until_returned() -> None:
    register_member("m1", "Alice")
    register_book("b1", "DDD")
    register_book("b2", "Refactoring")

    borrow_book("m1", "b1", today=date(2026, 5, 1))

    # 延滞状態を発生させるため、別の本を借りる時点で is_overdue を立てる必要があるが、
    # この悪い実装は "返却時にしか" overdue 計算しないため、
    # 借りる時点で延滞中扱いされない。これも仕様バグの一種。
    # ここではまず、延滞して返却 → overdue 解消 → 新規貸出可、という流れを確認するに留める。

    fine = return_book("m1", "b1", today=date(2026, 5, 20))
    assert fine > 0

    # 返却したので延滞解消、別の本を借りられる
    borrow_book("m1", "b2", today=date(2026, 5, 20))
