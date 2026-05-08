"""Phase 0 文法ツアーのテスト。pytest で緑になることを確認する。"""

from __future__ import annotations

import pytest
from tour import (
    InMemoryMemberRepository,
    Member,
    MemberNotFoundError,
    double_all,
    find_member,
    first_or,
)


def test_dataclass_basic() -> None:
    m = Member(id="m1", name="Alice", age=30)
    assert m.greet() == "Hello, Alice"


def test_mutation_via_method() -> None:
    m = Member(id="m1", name="Alice", age=30)
    m.rename("Bob")
    assert m.name == "Bob"


def test_protocol_structural_typing() -> None:
    repo = InMemoryMemberRepository()
    repo.save(Member(id="m1", name="Alice", age=30))

    # find_member は MemberRepository Protocol を要求するが、
    # InMemoryMemberRepository は宣言なしで満たす
    found = find_member(repo, "m1")
    assert found.name == "Alice"


def test_domain_exception() -> None:
    repo = InMemoryMemberRepository()
    with pytest.raises(MemberNotFoundError) as exc_info:
        find_member(repo, "missing")
    assert exc_info.value.member_id == "missing"


def test_list_comprehension() -> None:
    assert double_all([1, 2, 3]) == [2, 4, 6]


def test_generic_function() -> None:
    assert first_or([10, 20], default=0) == 10
    assert first_or([], default=99) == 99
