"""Phase 0 文法ツアーのテスト。pytest で緑になることを確認する。

Python 学習者向けメモ — pytest の超基本:
- ファイル名は test_*.py または *_test.py で pytest が自動収集する
- 関数名は test_* で始める
- アサーションは `assert <式>` だけでよい (他言語の assertEqual 等は不要)
- 失敗時には pytest が「左辺と右辺の差分」を自動で表示してくれる
- 例外を検証したいときは `with pytest.raises(ExcType) as exc_info:` ブロックを使う
"""

from __future__ import annotations

import pytest

# このプロジェクトでは pyproject.toml の [tool.pytest.ini_options] に
# pythonpath を設定していないが、pytest はテストファイルと同じディレクトリを
# 自動的に sys.path に追加するため、`from tour import ...` で兄弟ファイルを import できる。
from tour import (
    InMemoryMemberRepository,
    Member,
    MemberNotFoundError,
    double_all,
    find_member,
    first_or,
)


def test_dataclass_basic() -> None:
    # @dataclass によって __init__(id=..., name=..., age=...) が自動生成されているので、
    # キーワード引数でこう書ける
    m = Member(id="m1", name="Alice", age=30)
    assert m.greet() == "Hello, Alice"


def test_mutation_via_method() -> None:
    m = Member(id="m1", name="Alice", age=30)
    m.rename("Bob")
    # 同じインスタンスの name 属性が書き換わっている。
    # Go なら「ポインタレシーバ」を選んだ場合と同じ挙動 (notes.md 0.4.3 参照)
    assert m.name == "Bob"


def test_protocol_structural_typing() -> None:
    repo = InMemoryMemberRepository()
    repo.save(Member(id="m1", name="Alice", age=30))

    # find_member は MemberRepository Protocol を要求するが、
    # InMemoryMemberRepository は宣言なしで満たす (structural typing)
    found = find_member(repo, "m1")
    assert found.name == "Alice"


def test_domain_exception() -> None:
    repo = InMemoryMemberRepository()
    # pytest.raises(ExcType): 「このブロック内で ExcType が発生することを期待」。
    # 発生しなければテスト失敗、発生すれば exc_info.value に例外インスタンスが入る
    with pytest.raises(MemberNotFoundError) as exc_info:
        find_member(repo, "missing")
    # 例外クラスに持たせたカスタム属性 (member_id) もテストできる
    assert exc_info.value.member_id == "missing"


def test_list_comprehension() -> None:
    assert double_all([1, 2, 3]) == [2, 4, 6]


def test_generic_function() -> None:
    # TypeVar("T") で書いた first_or は呼び出しごとに T が解決される。
    # 1 回目は T=int、2 回目も T=int だが、型としては別解決
    assert first_or([10, 20], default=0) == 10
    assert first_or([], default=99) == 99
