"""Step 3.2 Repository (Port) + 3.3 UnitOfWork + その他の Port

Application 層に置く抽象。Infrastructure 層がこれらを実装する。
ここに具象 (DB / HTTP クライアント / Celery) は登場してはいけない。

------------------------------------------------------------------
Python 学習者向けメモ — Port を Protocol で書く / context manager protocol
------------------------------------------------------------------
- Port = 「私たちの Application 層が外に要求するインターフェース」。
  Clean Architecture の Port and Adapters (Hexagonal) パターンの「Port」。
  Python では Protocol で書くのが筋がいい (継承不要 = 構造的部分型)

- なぜ Repository を Aggregate Root ごとに 1 つ書くか:
    DDD では「Aggregate の境界 = トランザクションの境界 = Repository の単位」が原則。
    細かい SQL の DAO ではなく、「Member コレクションを扱う窓口」として粗く設計する

- 例外を Domain Error と区別して Application 層に置く理由:
    Domain Error (CannotBorrowError 等) = 「ドメインルール違反」を表す概念
    Application Error (MemberNotFoundError 等) = 「アプリケーション境界での失敗」を表す
    両者を分けると、上位レイヤ (HTTP/CLI Adapter) で扱いを変えられる
    (例: ドメイン違反 → 400 Bad Request、リポジトリ NotFound → 404)

- context manager protocol (__enter__ / __exit__):
    `with uow:` ブロックを使えるようにするためのメソッドペア
    __enter__: ブロック開始時に呼ばれる。返り値が `with ... as x:` の x に入る
    __exit__: ブロック終了時に必ず呼ばれる。例外があれば 3 引数で渡される
    例外型は types.TracebackType / type[BaseException] のように標準ライブラリ由来の型を使う

- Use Case → Port (Protocol) ← Adapter (Implementation) の依存関係:
    Use Case は Port (抽象) だけを知る。具体実装 (SQL / In-Memory) は知らない。
    Adapter は Port を満たす実装を提供するが、宣言的に「implements」する必要はない
    (Python の Protocol は構造的部分型なので、シグネチャ一致で自動的に満たす)
------------------------------------------------------------------
"""

from __future__ import annotations

from datetime import date
from types import TracebackType
from typing import Protocol

from library.domain.book import Book
from library.domain.loan import Loan
from library.domain.member import Member
from library.domain.value_objects import BookId, LoanId, MemberId

# --- Step 3.2 Repository (Aggregate Root ごとに 1 つ) ---


class MemberNotFoundError(Exception):
    """Application 層エラー。Domain ではなく境界での失敗を表す。"""


class BookNotFoundError(Exception): ...


class LoanNotFoundError(Exception): ...


class MemberRepository(Protocol):
    def get(self, member_id: MemberId) -> Member: ...
    def save(self, member: Member) -> None: ...


class BookRepository(Protocol):
    def get(self, book_id: BookId) -> Book: ...
    def save(self, book: Book) -> None: ...


class LoanRepository(Protocol):
    def get(self, loan_id: LoanId) -> Loan: ...
    def save(self, loan: Loan) -> None: ...
    def find_active_by_member_and_book(
        self, member_id: MemberId, book_id: BookId
    ) -> Loan: ...


# --- Step 3.3 Unit of Work ---


class UnitOfWork(Protocol):
    """複数 Repository 操作を 1 トランザクションに束ねる境界。

    Python の context manager として実装:
        with uow:
            ...
            uow.commit()
        # commit せず with を抜けると rollback

    Python 知識補足:
    - `with ... :` 構文は __enter__ / __exit__ を持つオブジェクトを要求する。
      これを「context manager protocol」と呼ぶ
    - 例外が発生したら __exit__ の 3 引数 (exc_type, exc, tb) に情報が入る。
      __exit__ が True を返すと例外は飲み込まれ、None / False を返すと再 raise される
    - 「commit せず with を抜けたら rollback」は実装側 (Infrastructure) で
      __exit__ 内に書く想定。Port では宣言だけする
    """

    def __enter__(self) -> UnitOfWork: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...


# --- 副次的な Port ---


class Clock(Protocol):
    """現在日時の取得を抽象化。テストで FixedClock に差し替えるため。"""

    def today(self) -> date: ...


class EventBus(Protocol):
    """Domain Event の配信先。In-Process でもメッセージブローカでも実装できる。"""

    def publish(self, event: object) -> None: ...
    def publish_all(self, events: list[object]) -> None: ...
