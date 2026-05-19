"""Step 3.5 DTO と Boundary

Use Case の入出力。Entity / Aggregate を境界の外に漏らさないための翻訳層。
すべて frozen=True で不変、振る舞いを持たない純粋なデータ。

------------------------------------------------------------------
Python 学習者向けメモ — DTO を frozen dataclass で書く理由
------------------------------------------------------------------
- DTO (Data Transfer Object) は「層を超えて値を運ぶための入れ物」。振る舞いを持たない
- 振る舞いがないなら普通の dict や TypedDict でも書けるが、frozen dataclass にすると:
    1) フィールド名と型がコード上で明示される (= IDE / pyright の補完が効く)
    2) 一度作ったら誰も書き換えられない (= 入力で渡した DTO が中で変わる事故を防げる)
    3) __eq__ が自動生成されるので、テストで assert == が書ける
- なぜ Command と Result を分けるか:
    Use Case の入力 (要求) と出力 (結果) を別の型にすることで、入出力の方向が型から読める
    Command = 「〜してください」、Result = 「〜しました」、と過去形/命令形で読み分け
- なぜ member_id 等の VO ではなく str を入れているか:
    DTO は外部境界 (HTTP / CLI / Worker) と接する型。MemberId のような VO は Domain 層の概念で、
    境界の外には漏らさない方針 (= Use Case 内で MemberId に詰め替える)
------------------------------------------------------------------
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

# --- Register Member ---


@dataclass(frozen=True)
class RegisterMemberCommand:
    name: str


@dataclass(frozen=True)
class RegisterMemberResult:
    member_id: str
    name: str


# --- Register Book ---


@dataclass(frozen=True)
class RegisterBookCommand:
    title: str


@dataclass(frozen=True)
class RegisterBookResult:
    book_id: str
    title: str


# --- Borrow Book ---


@dataclass(frozen=True)
class BorrowBookCommand:
    member_id: str
    book_id: str


@dataclass(frozen=True)
class BorrowBookResult:
    loan_id: str
    member_id: str
    book_id: str
    borrowed_at: date
    due_at: date


# --- Return Book ---


@dataclass(frozen=True)
class ReturnBookCommand:
    member_id: str
    book_id: str


@dataclass(frozen=True)
class ReturnBookResult:
    loan_id: str
    returned_at: date
    fine_yen: int
