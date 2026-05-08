"""Step 3.1 Use Case: 会員登録"""

from __future__ import annotations

from library.application.dto import RegisterMemberCommand, RegisterMemberResult
from library.application.ports import EventBus, MemberRepository, UnitOfWork
from library.domain.member import Member
from library.domain.value_objects import MemberId


class RegisterMemberUseCase:
    """新規会員を登録する。"""

    def __init__(
        self,
        members: MemberRepository,
        uow: UnitOfWork,
        events: EventBus,
    ) -> None:
        self._members = members
        self._uow = uow
        self._events = events

    def execute(self, cmd: RegisterMemberCommand) -> RegisterMemberResult:
        with self._uow:
            member_id = MemberId.new()
            member = Member(id=member_id, name=cmd.name)
            self._members.save(member)
            self._uow.commit()

        # commit 後にイベント発行（途中失敗時の二重発行を防ぐ）
        self._events.publish_all(member.pull_events())

        return RegisterMemberResult(member_id=str(member.id), name=member.name)
