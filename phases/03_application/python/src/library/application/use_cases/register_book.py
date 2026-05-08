"""Step 3.1 Use Case: 書籍登録"""

from __future__ import annotations

from library.application.dto import RegisterBookCommand, RegisterBookResult
from library.application.ports import BookRepository, EventBus, UnitOfWork
from library.domain.book import Book
from library.domain.value_objects import BookId


class RegisterBookUseCase:
    def __init__(
        self,
        books: BookRepository,
        uow: UnitOfWork,
        events: EventBus,
    ) -> None:
        self._books = books
        self._uow = uow
        self._events = events

    def execute(self, cmd: RegisterBookCommand) -> RegisterBookResult:
        with self._uow:
            book_id = BookId.new()
            book = Book(id=book_id, title=cmd.title)
            self._books.save(book)
            self._uow.commit()

        return RegisterBookResult(book_id=str(book.id), title=book.title)
