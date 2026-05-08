"""Step 3.3 In-Memory UnitOfWork

In-Memory なので「本物のロールバック」はせず、
commit されないまま with を抜けたら save した内容を巻き戻す簡易実装。
Phase 4 の SQL では本物のトランザクションになる。
"""

from __future__ import annotations

import copy
from types import TracebackType

from library.application.ports import UnitOfWork
from library.infrastructure.memory.repositories import (
    InMemoryBookRepository,
    InMemoryLoanRepository,
    InMemoryMemberRepository,
)


class InMemoryUnitOfWork(UnitOfWork):
    """In-Memory 実装の UoW。
    with に入る時にスナップショットを取り、commit されなければ元に戻す。
    """

    def __init__(
        self,
        members: InMemoryMemberRepository,
        books: InMemoryBookRepository,
        loans: InMemoryLoanRepository,
    ) -> None:
        self._members = members
        self._books = books
        self._loans = loans
        self._snapshot: tuple[dict, dict, dict] | None = None
        self._committed = False

    def __enter__(self) -> InMemoryUnitOfWork:
        # Aggregate の状態をスナップショット（深いコピー）
        self._snapshot = (
            copy.deepcopy(self._members._store),
            copy.deepcopy(self._books._store),
            copy.deepcopy(self._loans._store),
        )
        self._committed = False
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if not self._committed:
            self.rollback()

    def commit(self) -> None:
        self._committed = True

    def rollback(self) -> None:
        if self._snapshot is None:
            return
        m_snap, b_snap, l_snap = self._snapshot
        self._members._store = m_snap
        self._books._store = b_snap
        self._loans._store = l_snap
