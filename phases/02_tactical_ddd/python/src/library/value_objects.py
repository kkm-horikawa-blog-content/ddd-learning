"""Step 2.2 Value Object

すべて frozen=True で不変。値による等価性、コンストラクタでバリデーション。
Primitive Obsession の解消手段。

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- @dataclass(frozen=True):
    通常の @dataclass に frozen=True を加えると、
    1) インスタンス属性の再代入が禁止される (`self.value = ...` 不可)
    2) __hash__ が自動生成される (= set / dict のキーに使える)
    3) __eq__ も自動生成される (フィールド値による等価判定)
    Value Object の「不変・値で等価」という性質を 1 行で表現できる。

- __post_init__:
    @dataclass が自動生成する __init__ の直後に呼ばれるフック。
    バリデーションを書くのに最適。普通のクラスなら __init__ の中で if 文を書くが、
    dataclass では __init__ を上書きしたくないので __post_init__ を使う。

- @classmethod:
    第 1 引数が `cls` (クラス自身) になるメソッド。
    `MemberId.new()` のような「コンストラクタの別バージョン」(Named Constructor) を作るのに使う。
    Go の `func NewMemberId() MemberId` に相当。

- __str__:
    str(obj) や f-string ("{obj}") で呼ばれる「人間向け文字列表現」。
    対になる __repr__ は「デバッグ向け表現」。両者の使い分けは Python の慣習。

- uuid.uuid4().hex[:8]:
    ランダム UUID を 16 進文字列にして先頭 8 文字を取る。
    本番なら全 32 文字使う / 別の ID 採番方式を使うべきだが、学習用に短く読みやすくしている。
------------------------------------------------------------------
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

# --- ID 系 VO ---


@dataclass(frozen=True)
class MemberId:
    """会員 ID の Value Object。

    なぜ str ではなく MemberId クラスを作るのか:
    - 型システムが BookId と取り違えを防いでくれる (str だと区別不能)
    - バリデーション (空文字禁止・接頭辞ルール) を「ID という型の責務」として閉じ込められる
    - これが Primitive Obsession の解消 (Phase 1 では str を直に使っていた)
    """

    value: str

    def __post_init__(self) -> None:
        # frozen=True なので self.value = ... は禁止。検証のみ行う
        if not self.value:
            raise ValueError("member id cannot be empty")
        if not self.value.startswith("m-"):
            raise ValueError(f"member id must start with 'm-': {self.value}")

    @classmethod
    def new(cls) -> MemberId:
        """新しい ID を採番する Factory メソッド (Named Constructor)。
        DDD の Factory パターン (Step 2.7) の最小例。
        """
        return cls(value=f"m-{uuid.uuid4().hex[:8]}")

    def __str__(self) -> str:
        # f"{member_id}" のときに自動で呼ばれる。ログ出力で短く書けるようにする
        return self.value


@dataclass(frozen=True)
class BookId:
    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValueError("book id cannot be empty")
        if not self.value.startswith("b-"):
            raise ValueError(f"book id must start with 'b-': {self.value}")

    @classmethod
    def new(cls) -> BookId:
        return cls(value=f"b-{uuid.uuid4().hex[:8]}")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class LoanId:
    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValueError("loan id cannot be empty")

    @classmethod
    def new(cls) -> LoanId:
        return cls(value=f"l-{uuid.uuid4().hex[:8]}")

    def __str__(self) -> str:
        return self.value


# --- 業務概念の VO ---


@dataclass(frozen=True)
class Money:
    """金額。負数禁止。簡易のため通貨は円固定。

    Python 知識補足:
    - add / multiply は self を変更せず「新しい Money を返す」(不変 VO の常套手段)
    - frozen=True なので self.yen += other.yen のような書き方は実行時エラーになる
    """

    yen: int

    def __post_init__(self) -> None:
        if self.yen < 0:
            raise ValueError(f"money cannot be negative: {self.yen}")

    def add(self, other: Money) -> Money:
        # 新しい Money インスタンスを返す (関数型スタイル)
        return Money(yen=self.yen + other.yen)

    def multiply(self, n: int) -> Money:
        if n < 0:
            raise ValueError(f"cannot multiply money by negative: {n}")
        return Money(yen=self.yen * n)

    @classmethod
    def zero(cls) -> Money:
        # 「特別な値」を Named Constructor で表現する慣習
        return cls(yen=0)


@dataclass(frozen=True)
class LoanPeriod:
    """貸出期間。日数で表現する VO。

    Phase 1 では LOAN_PERIOD_DAYS という module-level int 定数だったのが、
    Phase 2 では「期間という型」に昇格している。これも Primitive Obsession の解消。
    """

    days: int

    def __post_init__(self) -> None:
        if self.days <= 0:
            raise ValueError(f"loan period must be positive: {self.days}")

    @classmethod
    def default(cls) -> LoanPeriod:
        """この図書館のデフォルト貸出期間 = 14 日"""
        return cls(days=14)
