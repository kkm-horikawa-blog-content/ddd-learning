"""Step 2.2 Value Object

すべて frozen=True で不変。値による等価性、コンストラクタでバリデーション。
Primitive Obsession の解消手段。
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

# --- ID 系 VO ---


@dataclass(frozen=True)
class MemberId:
    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValueError("member id cannot be empty")
        if not self.value.startswith("m-"):
            raise ValueError(f"member id must start with 'm-': {self.value}")

    @classmethod
    def new(cls) -> MemberId:
        return cls(value=f"m-{uuid.uuid4().hex[:8]}")

    def __str__(self) -> str:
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
    """金額。負数禁止。簡易のため通貨は円固定。"""

    yen: int

    def __post_init__(self) -> None:
        if self.yen < 0:
            raise ValueError(f"money cannot be negative: {self.yen}")

    def add(self, other: Money) -> Money:
        return Money(yen=self.yen + other.yen)

    def multiply(self, n: int) -> Money:
        if n < 0:
            raise ValueError(f"cannot multiply money by negative: {n}")
        return Money(yen=self.yen * n)

    @classmethod
    def zero(cls) -> Money:
        return cls(yen=0)


@dataclass(frozen=True)
class LoanPeriod:
    """貸出期間。日数で表現する VO。"""

    days: int

    def __post_init__(self) -> None:
        if self.days <= 0:
            raise ValueError(f"loan period must be positive: {self.days}")

    @classmethod
    def default(cls) -> LoanPeriod:
        """この図書館のデフォルト貸出期間 = 14 日"""
        return cls(days=14)
