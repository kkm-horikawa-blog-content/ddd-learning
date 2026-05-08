"""Step 3.1 Use Case: 返却"""

from __future__ import annotations

from library.application.dto import ReturnBookCommand, ReturnBookResult
from library.application.ports import (
    BookRepository,
    Clock,
    EventBus,
    LoanRepository,
    MemberRepository,
    UnitOfWork,
)
from library.domain.services import OverdueFineCalculator
from library.domain.value_objects import BookId, MemberId


class ReturnBookUseCase:
    def __init__(
        self,
        members: MemberRepository,
        books: BookRepository,
        loans: LoanRepository,
        uow: UnitOfWork,
        clock: Clock,
        events: EventBus,
        fine_calculator: OverdueFineCalculator,
    ) -> None:
        self._members = members
        self._books = books
        self._loans = loans
        self._uow = uow
        self._clock = clock
        self._events = events
        self._fine_calculator = fine_calculator

    def execute(self, cmd: ReturnBookCommand) -> ReturnBookResult:
        member_id = MemberId(value=cmd.member_id)
        book_id = BookId(value=cmd.book_id)
        today = self._clock.today()

        with self._uow:
            # 該当 Loan を探す（Repository に検索責務）
            loan = self._loans.find_active_by_member_and_book(member_id, book_id)
            member = self._members.get(member_id)
            book = self._books.get(book_id)

            # Loan の状態遷移と延滞料計算
            event = loan.return_at(
                today=today,
                fine_per_day=self._fine_calculator.fine_per_day,
            )
            book.return_from(member_id)
            member.record_return(loan.id)

            # 延滞中フラグは「他の active loan の中に延滞があるか」で判定
            # この情報は Repository に問い合わせる必要があるが、簡易のため
            # Member の active_loan_ids が空かつフラグが立っていれば下ろす
            if not member.active_loan_ids and member.is_overdue:
                member.resolve_overdue(today=today)

            self._loans.save(loan)
            self._books.save(book)
            self._members.save(member)

            self._uow.commit()

        self._events.publish_all(loan.pull_events())
        self._events.publish_all(member.pull_events())

        return ReturnBookResult(
            loan_id=str(loan.id),
            returned_at=event.returned_at,
            fine_yen=event.fine.yen,
        )
