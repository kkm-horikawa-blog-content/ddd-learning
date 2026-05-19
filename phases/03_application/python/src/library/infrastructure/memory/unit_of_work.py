"""Step 3.3 In-Memory UnitOfWork

In-Memory なので「本物のロールバック」はせず、
commit されないまま with を抜けたら save した内容を巻き戻す簡易実装。
Phase 4 の SQL では本物のトランザクションになる。

------------------------------------------------------------------
Python 学習者向けメモ — context manager で UoW を書く
------------------------------------------------------------------
- copy.deepcopy:
    オブジェクトの「深いコピー」を取る。dict の値が dict や list を含んでいても、
    すべて新しいインスタンスにコピーされる (= 参照を共有しない)。
    In-Memory UoW では、これでスナップショットを取って rollback 用に取っておく
    本番の SQL なら DB のトランザクションが代わりにやってくれる

- __enter__ / __exit__:
    `with uow as x:` のブロック開始時に __enter__、終了時に __exit__ が呼ばれる
    __exit__ は例外が出ていても必ず呼ばれる (Python の保証)
    引数 (exc_type, exc, tb): 例外があればその情報、なければすべて None
    戻り値: True を返すと例外を握り潰す、それ以外 (None / False) なら例外を再 raise

- Pythonic な context manager の別表現として、@contextlib.contextmanager デコレータも
  あるが、Protocol を満たすにはクラスベース (本ファイルのスタイル) が必要
------------------------------------------------------------------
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
