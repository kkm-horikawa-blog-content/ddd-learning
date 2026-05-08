"""Phase 0: Pythonist のための Go 文法ツアー (Python 側)

このファイルは notes.md の Step 0.4 で対比する Python 側のコード。
go/tour/tour.go と並べて読むこと。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

# --- 0.4.2 dataclass (Go の struct に対応) ---


@dataclass
class Member:
    id: str
    name: str
    age: int

    def greet(self) -> str:
        return f"Hello, {self.name}"

    def rename(self, new_name: str) -> None:
        # Python のメソッドは self を介して mutate できる
        # Go では明示的に "ポインタレシーバ" を選ぶ必要がある
        self.name = new_name


# --- 0.4.4 Protocol (Go の interface に対応) ---


class MemberRepository(Protocol):
    def find_by_id(self, member_id: str) -> Member: ...


class InMemoryMemberRepository:
    """Protocol を implement する宣言は不要。
    シグネチャが一致すれば自動的に MemberRepository を満たす（structural typing）。
    Go の interface もまったく同じ思想。
    """

    def __init__(self) -> None:
        self._store: dict[str, Member] = {}

    def save(self, member: Member) -> None:
        self._store[member.id] = member

    def find_by_id(self, member_id: str) -> Member:
        if member_id not in self._store:
            raise MemberNotFoundError(member_id)
        return self._store[member_id]


# --- 0.4.5 例外 (Go の error と対比) ---


class MemberNotFoundError(Exception):
    """Python ではドメインエラーを Exception のサブクラスとして定義する。
    Go では `var ErrMemberNotFound = errors.New("...")` という値として定義する。
    どちらも「ドメイン層に専用エラーを定義する」点は同じ。
    """

    def __init__(self, member_id: str) -> None:
        super().__init__(f"member not found: {member_id}")
        self.member_id = member_id


def find_member(repo: MemberRepository, member_id: str) -> Member:
    """Repo は Protocol（抽象）として宣言されているので、
    具体的な実装（InMemory / SQL / etc.）を知らない。
    これが Dependency Inversion の最小例。
    """
    return repo.find_by_id(member_id)


# --- 0.4.7 リスト操作 (Go のスライスと対比) ---


def double_all(xs: list[int]) -> list[int]:
    """Python の内包表記。Go では for ループ + append で書く。
    """
    return [x * 2 for x in xs]


# --- 0.4.8 ジェネリクス ---


from typing import TypeVar

T = TypeVar("T")


def first_or(xs: list[T], default: T) -> T:
    """Go では `func FirstOr[T any](xs []T, default_ T) T` と書く。
    """
    return xs[0] if xs else default
