"""Step 2.1 / 2.4 / 2.5 Book Aggregate

Book は Aggregate Root。
不変条件:
  - 同時に 1 人しか借りられない (borrowed_by が None または特定の MemberId)

------------------------------------------------------------------
Python 学習者向けメモ — Entity / Aggregate Root を Python で書くときの作法
------------------------------------------------------------------
- VO (MemberId 等) は frozen dataclass で書いたが、Entity (Book / Member / Loan) は
  「ライフサイクルがあって状態が変わる」ものなので、通常のクラスで書く。
  この使い分けが DDD で重要 (notes.md Step 2.1 / 2.2 を参照)。

- アンダースコア接頭辞 (_id, _title, _borrowed_by):
    Python に厳密な private はない。慣習として「_」始まりは「外から触らないで」のサイン。
    外向きの読み取りは @property で公開し、書き換えは振る舞いメソッド (lend_to 等) のみ許す。
    これが「Tell, Don't Ask」を実現する Python での書き方。

- @property:
    `book.is_available` のように属性アクセス記法でメソッドを呼べるようにするデコレータ。
    呼び出し側を `book.is_available()` ではなく `book.is_available` と書けるので、
    実装が単純な属性返しなのか計算なのかを呼び出し側に意識させずに済む。

- __eq__ / __hash__ をなぜ自分で実装するのか:
    Entity の等価性は「ID が同じか」で判定するのが DDD のルール (= 同一性 / identity)。
    dataclass の自動生成だと「全フィールドが同じか」になってしまうので、自分で書く必要がある。
    __eq__ を定義したクラスは __hash__ が自動で None になる (= ハッシュ不可) ので、
    set / dict のキーに使いたいなら __hash__ も自分で書く必要がある。

- NotImplemented:
    __eq__ で「比較対象が別の型のとき」に返す特別な値。
    False を返すのではなく NotImplemented を返すと、Python は逆向きの比較も試してくれる。
    Python の特殊メソッド作法。

- f"{self._title!r}":
    f-string の `!r` は「repr() を呼ぶ」フォーマット指定。
    文字列なら "title" → 'title' (引用符付き) のようにデバッグしやすい形になる。
------------------------------------------------------------------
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
        # 計算プロパティ。内部状態 (borrowed_by) を直接見せず「貸出可能か」を意味として返す
        return self._borrowed_by is None

    @property
    def borrowed_by(self) -> MemberId | None:
        return self._borrowed_by

    def __eq__(self, other: object) -> bool:
        # Entity の等価性 = ID 一致 (DDD のルール)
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
