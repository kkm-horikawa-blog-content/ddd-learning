"""Step 2.1 / 2.4 / 2.5 Book Aggregate

Book は Aggregate Root。
不変条件:
  - 同時に 1 人しか借りられない (borrowed_by が None または特定の MemberId)
"""

from __future__ import annotations

from library.domain.errors import BookNotAvailableError, CannotReturnError
from library.domain.value_objects import BookId, MemberId


class Book:
    """本 Aggregate Root。"""

    def __init__(
        self,
        id: BookId,
        title: str,
        borrowed_by: MemberId | None = None,
    ) -> None:
        if not title:
            raise ValueError("book title cannot be empty")
        self._id = id
        self._title = title
        self._borrowed_by = borrowed_by

    @property
    def id(self) -> BookId:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @property
    def is_available(self) -> bool:
        return self._borrowed_by is None

    @property
    def borrowed_by(self) -> MemberId | None:
        return self._borrowed_by

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    def __repr__(self) -> str:
        return f"Book(id={self._id}, title={self._title!r})"

    def lend_to(self, member_id: MemberId) -> None:
        """貸出状態にする。Book 側の不変条件チェック。"""
        if self._borrowed_by is not None:
            raise BookNotAvailableError(
                f"book {self._id} already borrowed by {self._borrowed_by}"
            )
        self._borrowed_by = member_id

    def return_from(self, member_id: MemberId) -> None:
        """返却状態にする。返却者が本当に借りていたかも確認。"""
        if self._borrowed_by is None:
            raise CannotReturnError(f"book {self._id} is not borrowed")
        if self._borrowed_by != member_id:
            raise CannotReturnError(
                f"book {self._id} was borrowed by {self._borrowed_by}, not {member_id}"
            )
        self._borrowed_by = None
