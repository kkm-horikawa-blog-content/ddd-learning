"""Phase 3 統合テスト: 全 Use Case を Composition Root 経由で組み立てて、
End-to-End シナリオを通す。

ドメインユニットテスト (Phase 2 から再録不要) と違い、ここでは
「Use Case + Repository + UoW + EventBus が協調して動くか」を検証する。
これが「契約テスト」の典型。

------------------------------------------------------------------
Python 学習者向けメモ — 統合テストで使う Python 機能
------------------------------------------------------------------
- build_container(today=...) でテスト用 Container を作る:
    本番では SystemClock、テストでは FixedClock になる仕掛け。
    1 関数で「全部入りインスタンス」が手に入るのが Composition Root の効用
- isinstance(e, BookBorrowed):
    `type(e) == BookBorrowed` でなく isinstance を使うのが Python の慣習。
    サブクラスも True を返すので、将来のイベント拡張に強い
- `for e in c.events.published if isinstance(e, BookBorrowed)`:
    リスト内包表記 + 型フィルタの組み合わせ。型ガードとしても働く
    (pyright は内包表記の中で e の型を BookBorrowed に絞り込む)
- assert を多用するが、pytest が自動で「実際の値」を表示してくれるので
  unittest の assertEqual のような専用 API は不要
------------------------------------------------------------------
"""

from __future__ import annotations

from datetime import date

import pytest
from library.application.dto import (
    BorrowBookCommand,
    RegisterBookCommand,
    RegisterMemberCommand,
    ReturnBookCommand,
)
from library.composition_root import build_container
from library.domain.errors import CannotBorrowError
from library.domain.events import BookBorrowed, BookReturned


def test_full_borrow_and_return_cycle() -> None:
    c = build_container(today=date(2026, 5, 1))

    member = c.register_member.execute(RegisterMemberCommand(name="Alice"))
    book = c.register_book.execute(RegisterBookCommand(title="Clean Architecture"))

    # 貸出
    borrow = c.borrow_book.execute(
        BorrowBookCommand(member_id=member.member_id, book_id=book.book_id)
    )
    assert borrow.borrowed_at == date(2026, 5, 1)
    assert borrow.due_at == date(2026, 5, 15)

    # 期間内に返却 → 延滞料 0
    ret = c.return_book.execute(
        ReturnBookCommand(member_id=member.member_id, book_id=book.book_id)
    )
    assert ret.fine_yen == 0


def test_overdue_return_charges_fine() -> None:
    c = build_container(today=date(2026, 5, 1))
    m = c.register_member.execute(RegisterMemberCommand(name="Alice"))
    b = c.register_book.execute(RegisterBookCommand(title="DDD"))

    c.borrow_book.execute(BorrowBookCommand(member_id=m.member_id, book_id=b.book_id))

    # Clock を進める
    from library.infrastructure.memory.clock import FixedClock

    # 直接 Container の clock を差し替える簡易手段（テスト都合）
    new_clock = FixedClock(date(2026, 5, 25))  # 10 日延滞
    c.return_book._clock = new_clock  # type: ignore[attr-defined]

    ret = c.return_book.execute(
        ReturnBookCommand(member_id=m.member_id, book_id=b.book_id)
    )
    assert ret.fine_yen == 10 * 100  # 10 日 × 100 円


def test_max_loans_enforced_across_use_cases() -> None:
    c = build_container(today=date(2026, 5, 1))
    m = c.register_member.execute(RegisterMemberCommand(name="Alice"))
    book_ids = [
        c.register_book.execute(RegisterBookCommand(title=f"book{i}")).book_id
        for i in range(4)
    ]

    for i in range(3):
        c.borrow_book.execute(
            BorrowBookCommand(member_id=m.member_id, book_id=book_ids[i])
        )

    # 4 冊目は弾かれる (Aggregate の不変条件が UoW 越しに守られている)
    with pytest.raises(CannotBorrowError):
        c.borrow_book.execute(
            BorrowBookCommand(member_id=m.member_id, book_id=book_ids[3])
        )


def test_uow_rollback_on_failure_keeps_state_consistent() -> None:
    """Use Case の途中で例外が出たとき、Repository の状態が巻き戻ることを確認。"""
    from library.domain.errors import BookNotAvailableError
    from library.domain.value_objects import MemberId

    c = build_container(today=date(2026, 5, 1))
    m = c.register_member.execute(RegisterMemberCommand(name="Alice"))
    b = c.register_book.execute(RegisterBookCommand(title="x"))

    # まず 1 回貸出を完了させて Member の active_loans を 1 にする
    c.borrow_book.execute(BorrowBookCommand(member_id=m.member_id, book_id=b.book_id))
    member_id = MemberId(value=m.member_id)
    assert c.members.get(member_id).active_loans_count == 1

    # 同じ本をもう一度借りようとすると BookNotAvailableError → UoW がロールバック
    with pytest.raises(BookNotAvailableError):
        c.borrow_book.execute(
            BorrowBookCommand(member_id=m.member_id, book_id=b.book_id)
        )

    # active_loans は変わっていないこと（borrow の部分適用が巻き戻されている）
    assert c.members.get(member_id).active_loans_count == 1


def test_events_are_published() -> None:
    c = build_container(today=date(2026, 5, 1))
    m = c.register_member.execute(RegisterMemberCommand(name="Alice"))
    b = c.register_book.execute(RegisterBookCommand(title="x"))

    c.borrow_book.execute(BorrowBookCommand(member_id=m.member_id, book_id=b.book_id))
    c.return_book.execute(ReturnBookCommand(member_id=m.member_id, book_id=b.book_id))

    # BookBorrowed と BookReturned が発行されている
    types = [type(e).__name__ for e in c.events.published]
    assert "BookBorrowed" in types
    assert "BookReturned" in types

    # 詳細チェック
    borrowed_events = [e for e in c.events.published if isinstance(e, BookBorrowed)]
    returned_events = [e for e in c.events.published if isinstance(e, BookReturned)]
    assert len(borrowed_events) == 1
    assert len(returned_events) == 1
