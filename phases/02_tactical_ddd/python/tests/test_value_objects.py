"""Step 2.2 Value Object のテスト。"""

from __future__ import annotations

import pytest
from library.value_objects import BookId, LoanPeriod, MemberId, Money


class TestMemberId:
    def test_valid(self) -> None:
        m = MemberId(value="m-12345678")
        assert str(m) == "m-12345678"

    def test_empty_rejected(self) -> None:
        with pytest.raises(ValueError):
            MemberId(value="")

    def test_prefix_required(self) -> None:
        with pytest.raises(ValueError):
            MemberId(value="12345678")

    def test_equality_by_value(self) -> None:
        a = MemberId(value="m-001")
        b = MemberId(value="m-001")
        assert a == b
        assert hash(a) == hash(b)

    def test_immutable(self) -> None:
        m = MemberId(value="m-001")
        with pytest.raises(Exception):
            m.value = "m-999"  # type: ignore[misc]

    def test_new_generates_unique(self) -> None:
        a = MemberId.new()
        b = MemberId.new()
        assert a != b


class TestBookId:
    def test_valid(self) -> None:
        assert str(BookId(value="b-abc")) == "b-abc"

    def test_prefix_required(self) -> None:
        with pytest.raises(ValueError):
            BookId(value="abc")


class TestMoney:
    def test_zero(self) -> None:
        assert Money.zero().yen == 0

    def test_positive_ok(self) -> None:
        assert Money(yen=100).yen == 100

    def test_negative_rejected(self) -> None:
        with pytest.raises(ValueError):
            Money(yen=-1)

    def test_equality_by_value(self) -> None:
        assert Money(yen=100) == Money(yen=100)
        assert Money(yen=100) != Money(yen=200)

    def test_add_returns_new(self) -> None:
        a = Money(yen=100)
        b = Money(yen=50)
        c = a.add(b)
        assert c == Money(yen=150)
        assert a == Money(yen=100)  # 元のインスタンスは不変

    def test_multiply(self) -> None:
        assert Money(yen=100).multiply(5) == Money(yen=500)
        assert Money(yen=100).multiply(0) == Money.zero()

    def test_multiply_negative_rejected(self) -> None:
        with pytest.raises(ValueError):
            Money(yen=100).multiply(-1)


class TestLoanPeriod:
    def test_default_is_14_days(self) -> None:
        assert LoanPeriod.default().days == 14

    def test_zero_days_rejected(self) -> None:
        with pytest.raises(ValueError):
            LoanPeriod(days=0)

    def test_negative_rejected(self) -> None:
        with pytest.raises(ValueError):
            LoanPeriod(days=-1)
