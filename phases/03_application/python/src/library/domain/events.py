"""Step 2.6 Domain Event

過去形命名。frozen=True で不変。
このフェーズでは Aggregate 内に貯めて、外部から pull する形で扱う。
配信 (EventBus) は Phase 4 で扱う。

Python 学習者向けメモ:
- Domain Event は「起こった事実」の記録。frozen=True dataclass がうってつけ
  (= 過去のことだから絶対に書き換わってはいけない、という意図を型で表現)
- 「BookBorrowed」のように過去形/受動態の命名にするのが DDD の慣習
- このフェーズでは Event を作って Aggregate 内のリストに溜めておくだけ。
  実際の配信 (publisher / subscriber) は Phase 4 (EventBus) で扱う
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from library.domain.value_objects import BookId, LoanId, MemberId, Money


@dataclass(frozen=True)
class BookBorrowed:
    """貸出が発生した、という事実。"""

    member_id: MemberId
    book_id: BookId
    loan_id: LoanId
    borrowed_at: date
    due_at: date


@dataclass(frozen=True)
class BookReturned:
    """返却が発生した、という事実。"""

    member_id: MemberId
    book_id: BookId
    loan_id: LoanId
    returned_at: date
    fine: Money  # 延滞料（0 円もあり得る）


@dataclass(frozen=True)
class MemberBecameOverdue:
    """会員が延滞状態になった、という事実。"""

    member_id: MemberId
    occurred_at: date


@dataclass(frozen=True)
class MemberOverdueResolved:
    """会員の延滞状態が解消された、という事実。"""

    member_id: MemberId
    occurred_at: date
