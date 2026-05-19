"""Step 3.1 Use Case: 貸出 — Phase 3 の主役

Phase 1 の borrow_book 関数 (God Function) が、ここでは「手続きの記述」に絞られていることを
注目してほしい。ビジネスルールの判定は Member / Book / Loan の Aggregate メソッドに任せている。

------------------------------------------------------------------
Python 学習者向けメモ — Use Case を Python で書くときの定型
------------------------------------------------------------------
- 1 Use Case = 1 クラス (Interactor パターン):
    呼び出し点は `execute(cmd) -> result` の 1 メソッドだけ
    依存は __init__ で受け取る (= Constructor Injection)
- __init__ で受け取る型はすべて Protocol (Port) なので、テストでは In-Memory 実装、
  本番では SQL 実装、と差し替えできる。これが「Dependency Inversion」の効果
- `with self._uow:` でトランザクション境界を表現:
    例外時は UoW の __exit__ で rollback される設計 (実装側で書く)
    正常時は明示的に commit() を呼ぶ
- イベント発行を commit の「後」にしている理由:
    commit する前にイベントを送ってしまうと、トランザクションが rollback されたときに
    「実は起きなかったこと」を周囲に通知してしまう。これが Outbox パターンの動機 (Phase 4)
- str(loan.id) / str(member.id):
    Domain では MemberId VO を使うが、DTO に詰めるときは str に変換して境界の外に出す。
    VO 側で __str__ を定義しているので f-string や str() で簡潔に書ける
------------------------------------------------------------------
"""

from __future__ import annotations

from library.application.dto import BorrowBookCommand, BorrowBookResult
from library.application.ports import (
    BookRepository,
    Clock,
    EventBus,
    LoanRepository,
    MemberRepository,
    UnitOfWork,
)
from library.domain.loan import Loan
from library.domain.value_objects import BookId, MemberId


class BorrowBookUseCase:
    def __init__(
        self,
        members: MemberRepository,
        books: BookRepository,
        loans: LoanRepository,
        uow: UnitOfWork,
        clock: Clock,
        events: EventBus,
    ) -> None:
        self._members = members
        self._books = books
        self._loans = loans
        self._uow = uow
        self._clock = clock
        self._events = events

    def execute(self, cmd: BorrowBookCommand) -> BorrowBookResult:
        member_id = MemberId(value=cmd.member_id)
        book_id = BookId(value=cmd.book_id)
        today = self._clock.today()

        with self._uow:
            # 1. 必要な Aggregate をロード
            member = self._members.get(member_id)
            book = self._books.get(book_id)

            # 2. Loan を Factory で発行（不変条件は Aggregate 内）
            loan = Loan.issue(member_id=member.id, book_id=book.id, today=today)

            # 3. 各 Aggregate の状態遷移
            #    Member.borrow が CannotBorrowError を投げれば、UoW は rollback で抜ける
            member.borrow(
                book_id=book.id,
                loan_id=loan.id,
                today=today,
            )
            book.lend_to(member.id)

            # 4. 永続化
            self._members.save(member)
            self._books.save(book)
            self._loans.save(loan)

            # 5. commit
            self._uow.commit()

        # 6. commit 後にイベント発行
        self._events.publish_all(member.pull_events())
        self._events.publish_all(loan.pull_events())

        return BorrowBookResult(
            loan_id=str(loan.id),
            member_id=str(member.id),
            book_id=str(book.id),
            borrowed_at=loan.window.borrowed_at,
            due_at=loan.window.due_at,
        )
