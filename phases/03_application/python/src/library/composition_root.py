"""Step 3.6 Composition Root

ここが「依存解決の単一の場所」。
Use Case を作るためのコードはこのファイル 1 箇所だけに置く。

このフェーズでは In-Memory 実装で組み立てる。
Phase 5 の HTTP アダプタからもこれを呼ぶ（FastAPI の Depends に渡す等）。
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
