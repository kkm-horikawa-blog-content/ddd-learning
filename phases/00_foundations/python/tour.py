"""Phase 0: Pythonist のための Go 文法ツアー (Python 側)

このファイルは notes.md の Step 0.4 で対比する Python 側のコード。
go/tour/tour.go と並べて読むこと。

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- from __future__ import annotations:
    型ヒントを「文字列として遅延評価」させるための future import。
    自己参照型や循環参照、まだ定義されていない型を型ヒントに書きやすくなる。
    DDD では型を明示する場面が多いので入れておくと無難。

- @dataclass:
    クラスに __init__ / __eq__ / __repr__ を自動生成するデコレータ。
    手で書くと冗長な「データ運搬用クラス」を 1 行で宣言できる。
    Go の struct とほぼ同じポジション (notes.md 0.4.2 参照)。

- typing.Protocol:
    「メソッドのシグネチャが一致すれば型として認める」 = 構造的部分型 (structural typing)。
    Java/C# の interface のように「明示的に implements する」必要がない。
    Go の interface と同じ哲学で、Clean Architecture の Port を表現するのにぴったり。

- TypeVar:
    ジェネリクスの型変数。`T = TypeVar("T")` と書いて、関数やクラスで `T` を使う。
    Python 3.12 以降は `def first_or[T](xs: list[T], default: T) -> T:` という
    新構文も使えるが、3.12 未満との互換性のため従来構文 (TypeVar) を採用。
------------------------------------------------------------------
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

# --- 0.4.2 dataclass (Go の struct に対応) ---


@dataclass
class Member:
    """`@dataclass` を付けるだけで __init__ / __eq__ / __repr__ が自動生成される。

    手で書くとこうなる:
        class Member:
            def __init__(self, id: str, name: str, age: int) -> None:
                self.id = id
                self.name = name
                self.age = age
            def __eq__(self, other): ...
            def __repr__(self): ...

    Pythonist でも dataclass はあまり使ってこなかったかもしれないが、
    DDD で Entity / VO を扱うときには必須レベルの道具になる。
    """

    id: str
    name: str
    age: int

    def greet(self) -> str:
        # f-string: f"..." の中で {変数名} が補完される。Go の fmt.Sprintf 相当
        return f"Hello, {self.name}"

    def rename(self, new_name: str) -> None:
        # Python のメソッドは self を介して mutate できる
        # Go では明示的に "ポインタレシーバ" を選ぶ必要がある
        self.name = new_name


# --- 0.4.4 Protocol (Go の interface に対応) ---


class MemberRepository(Protocol):
    """構造的部分型 (structural typing) を Python の型システムで表現する道具。

    `class X(Protocol)` で「インターフェース定義」になる。
    実装側は `class Impl(MemberRepository)` のように継承する必要はなく、
    同じシグネチャのメソッドを持っていれば自動的に「MemberRepository として扱える」。

    abc.ABC との違い:
    - ABC: 継承を強制する (名前的部分型 / nominal typing)。Java の interface に近い
    - Protocol: 継承不要 (構造的部分型 / structural typing)。Go の interface に近い

    Clean Architecture の Port は Protocol で書くのが筋がいい。
    Domain 層が「私は X が必要だ」と宣言し、Infrastructure 層は
    Domain を import せずに勝手に同じシグネチャで実装すればよい。
    """

    def find_by_id(self, member_id: str) -> Member: ...
    # 関数本体 `...` (Ellipsis): 「実装は不要」の意。pass でも同じだが、
    # Protocol / 抽象メソッドでは `...` を書くのが慣習


class InMemoryMemberRepository:
    """Protocol を implement する宣言は不要。
    シグネチャが一致すれば自動的に MemberRepository を満たす (structural typing)。
    Go の interface もまったく同じ思想。
    """

    def __init__(self) -> None:
        # _store: 先頭アンダースコアは「外から触らないでね」の慣習 (Python の擬似 private)
        # 型ヒント `dict[str, Member]`: Python 3.9 以降ならこう書ける。
        # 古い書き方は `Dict[str, Member]` (typing から import)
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

    Python 知識補足:
    - 例外クラスは Exception (もしくは ValueError 等のサブクラス) を継承して作る
    - super().__init__(message) で親 Exception にメッセージを渡す
    - 追加の属性 (ここでは member_id) を持たせれば、except 側で取り出せる
    """

    def __init__(self, member_id: str) -> None:
        super().__init__(f"member not found: {member_id}")
        self.member_id = member_id


def find_member(repo: MemberRepository, member_id: str) -> Member:
    """Repo は Protocol (抽象) として宣言されているので、
    具体的な実装 (InMemory / SQL / etc.) を知らない。
    これが Dependency Inversion の最小例。
    """
    return repo.find_by_id(member_id)


# --- 0.4.7 リスト操作 (Go のスライスと対比) ---


def double_all(xs: list[int]) -> list[int]:
    """Python の内包表記 (list comprehension)。
    `[式 for 変数 in 反復可能]` で新しいリストを作る。
    Go では for ループ + append で書く必要がある (Phase 0 notes.md 0.4.7 参照)。
    """
    return [x * 2 for x in xs]


# --- 0.4.8 ジェネリクス ---


from typing import TypeVar

# TypeVar("T") = 「ここで T という型変数を作る」宣言。
# 関数シグネチャで使うと「呼び出し側が決めた型を伝播させる」効果がある。
# 例: first_or([1,2], 0) → T は int に確定 → 戻り値も int
T = TypeVar("T")


def first_or(xs: list[T], default: T) -> T:
    """Go では `func FirstOr[T any](xs []T, default_ T) T` と書く。

    Python 3.12 以降なら新構文で `def first_or[T](xs: list[T], default: T) -> T:`
    と書け、TypeVar の宣言を省略できる。
    """
    # 三項演算子 `a if cond else b`: 「cond が真なら a、偽なら b」。Go には無い構文
    return xs[0] if xs else default
