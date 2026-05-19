"""Step 3.6 Composition Root

ここが「依存解決の単一の場所」。
Use Case を作るためのコードはこのファイル 1 箇所だけに置く。

このフェーズでは In-Memory 実装で組み立てる。
Phase 5 の HTTP アダプタからもこれを呼ぶ (FastAPI の Depends に渡す等)。

------------------------------------------------------------------
Python 学習者向けメモ — Composition Root を Python で素直に書く
------------------------------------------------------------------
- DI ライブラリ (dependency-injector / inject / FastAPI の Depends) を使わなくても、
  ただの関数で十分という主張。Python では「明示的に >>>>>>>>>>>>>>>> 暗黙的」が筋
- Container は dataclass:
    Use Case とインフラの参照をまとめて持つ単純な入れ物。@dataclass で十分
- なぜ infra (InMemoryMemberRepository 等) も Container に含めるか:
    テストや CLI から「現在の状態を覗きたい」場面があるため。
    本番では infra をコンテナ外に閉じ込めるのが筋だが、In-Memory 学習用なので公開
- build_container 関数の責務:
    1) 具体実装をすべて new する  ← ここが唯一の「具体型を知る場所」
    2) Port (Protocol) として Use Case に渡す
    3) 組み上がった Container を返す
    上位層 (HTTP / CLI / テスト) は build_container() を呼ぶだけで完結
------------------------------------------------------------------
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from library.application.use_cases.borrow_book import BorrowBookUseCase
from library.application.use_cases.register_book import RegisterBookUseCase
from library.application.use_cases.register_member import RegisterMemberUseCase
from library.application.use_cases.return_book import ReturnBookUseCase
from library.domain.services import OverdueFineCalculator
from library.infrastructure.memory.clock import FixedClock, SystemClock
from library.infrastructure.memory.event_bus import InProcessEventBus
from library.infrastructure.memory.repositories import (
    InMemoryBookRepository,
    InMemoryLoanRepository,
    InMemoryMemberRepository,
)
from library.infrastructure.memory.unit_of_work import InMemoryUnitOfWork


@dataclass
class Container:
    """全 Use Case と依存を保持するコンテナ。
    DI ライブラリは使わず、ただの dataclass。
    """

    register_member: RegisterMemberUseCase
    register_book: RegisterBookUseCase
    borrow_book: BorrowBookUseCase
    return_book: ReturnBookUseCase

    # テストで状態を覗くため infra も保持
    members: InMemoryMemberRepository
    books: InMemoryBookRepository
    loans: InMemoryLoanRepository
    events: InProcessEventBus


def build_container(today: date | None = None) -> Container:
    """In-Memory 実装で全 Use Case を組み立てる。
    today を指定すると FixedClock、None なら SystemClock。
    """
    members = InMemoryMemberRepository()
    books = InMemoryBookRepository()
    loans = InMemoryLoanRepository()
    uow = InMemoryUnitOfWork(members, books, loans)
    clock = FixedClock(today) if today else SystemClock()
    events = InProcessEventBus()
    fine_calc = OverdueFineCalculator.default()

    return Container(
        register_member=RegisterMemberUseCase(members, uow, events),
        register_book=RegisterBookUseCase(books, uow, events),
        borrow_book=BorrowBookUseCase(members, books, loans, uow, clock, events),
        return_book=ReturnBookUseCase(
            members, books, loans, uow, clock, events, fine_calc
        ),
        members=members,
        books=books,
        loans=loans,
        events=events,
    )
