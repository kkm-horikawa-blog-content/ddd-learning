"""Phase 1: 図書貸出システムの「悪い実装」(Python)

⚠️ これは悪い見本。Phase 2 以降で段階的にリファクタリングする出発点。

含まれる悪臭:
- God Function (borrow_book / return_book に責務を詰め込みすぎ)
- Primitive Obsession (str / int だらけ、ドメイン概念が型で表現されていない)
- Feature Envy (関数がデータを取り出して外で判断)
- Shotgun Surgery (ルールが定数とコードに散らばる)
- Anemic Domain Model (members/books は dict でロジックなし)

------------------------------------------------------------------
Python 学習者向けメモ — このファイルで登場する Python 機能
------------------------------------------------------------------
- dict[str, dict]:
    辞書 (連想配列)。`dict[キー型, 値型]` で中身の型を表現できる (Python 3.9+)。
    ここでは「id (str) → 会員データ (dict)」を意図している。
    本来はクラスにすべき構造を dict で持たせているのが「Anemic Domain Model」の臭い。

- date / timedelta (datetime モジュール):
    - date: 年月日。date.today() で今日が取れる
    - timedelta: 期間 (日数差など)。date + timedelta(days=14) で 14 日後の date が得られる
    - (today - due_at).days で日数差を取れる

- ジェネレータ式 + any(...):
    `any(条件 for x in xs)` は「ひとつでも True なら True」。
    内包表記の角括弧を丸括弧に変えると「ジェネレータ式」になり、リストを作らずに評価できる。
    `return_book` で「他に延滞中のローンが残っているか」を判定するのに使う。
------------------------------------------------------------------
"""

from __future__ import annotations

from datetime import date, timedelta

# ---- "DB" 相当のグローバル状態 (悪臭: モジュール状態) ----
# 本来なら Repository に隠蔽すべきだが、わざとベタ書き。

members: dict[str, dict] = {}
"""
members[id] = {
    "id": str,
    "name": str,
    "loans_count": int,           # 現在借りている冊数
    "is_overdue": bool,            # 延滞中フラグ
}
"""

books: dict[str, dict] = {}
"""
books[id] = {
    "id": str,
    "title": str,
    "available": bool,             # 貸出可能か
}
"""

loans: list[dict] = []
"""
各 loan = {
    "member_id": str,
    "book_id": str,
    "borrowed_at": date,
    "due_at": date,
    "returned_at": date | None,
}
"""

# ---- 設定値 (悪臭: マジックナンバーの定数化はしたが Member の概念に紐付いていない) ----

MAX_ACTIVE_LOANS = 3
LOAN_PERIOD_DAYS = 14
OVERDUE_FINE_PER_DAY = 100  # 円


# ---- 操作 (God Function の塊) ----


def register_member(member_id: str, name: str) -> None:
    if member_id in members:
        raise ValueError(f"member already exists: {member_id}")
    members[member_id] = {
        "id": member_id,
        "name": name,
        "loans_count": 0,
        "is_overdue": False,
    }


def register_book(book_id: str, title: str) -> None:
    if book_id in books:
        raise ValueError(f"book already exists: {book_id}")
    books[book_id] = {
        "id": book_id,
        "title": title,
        "available": True,
    }


def borrow_book(member_id: str, book_id: str, today: date | None = None) -> dict:
    """悪臭: この関数は 9 つのことをやっている。
    1. 会員存在確認 / 2. 会員延滞確認 / 3. 会員貸出上限確認
    / 4. 本存在確認 / 5. 本可用性確認 / 6. 貸出期限計算
    / 7. 本在庫更新 / 8. 会員貸出数更新 / 9. 貸出記録追加
    """
    today = today or date.today()

    # 1. 会員存在確認
    if member_id not in members:
        raise ValueError(f"member not found: {member_id}")
    member = members[member_id]

    # 2. 会員延滞確認 (Feature Envy: member の中身を見て外で判断)
    if member["is_overdue"]:
        raise ValueError(f"member is overdue, cannot borrow: {member_id}")

    # 3. 会員貸出上限確認 (Shotgun Surgery: MAX_ACTIVE_LOANS が member の外にある)
    if member["loans_count"] >= MAX_ACTIVE_LOANS:
        raise ValueError(
            f"member already has max loans ({MAX_ACTIVE_LOANS}): {member_id}"
        )

    # 4. 本存在確認
    if book_id not in books:
        raise ValueError(f"book not found: {book_id}")
    book = books[book_id]

    # 5. 本可用性確認
    if not book["available"]:
        raise ValueError(f"book not available: {book_id}")

    # 6. 貸出期限計算 (LOAN_PERIOD_DAYS も Member/Loan の外にある)
    due_at = today + timedelta(days=LOAN_PERIOD_DAYS)

    # 7. 本在庫更新
    book["available"] = False

    # 8. 会員貸出数更新
    member["loans_count"] += 1

    # 9. 貸出記録追加
    loan = {
        "member_id": member_id,
        "book_id": book_id,
        "borrowed_at": today,
        "due_at": due_at,
        "returned_at": None,
    }
    loans.append(loan)
    return loan


def return_book(member_id: str, book_id: str, today: date | None = None) -> int:
    """返却処理。延滞料金を返す。
    悪臭: 同じく God Function、複数の責務が同居。
    """
    today = today or date.today()

    # 該当 loan を探す (悪臭: 線形探索)
    target = None
    for loan in loans:
        if (
            loan["member_id"] == member_id
            and loan["book_id"] == book_id
            and loan["returned_at"] is None
        ):
            target = loan
            break

    if target is None:
        raise ValueError(f"active loan not found: {member_id} / {book_id}")

    # 延滞料計算 (悪臭: 計算ロジックが他の責務と同じ関数に同居)
    fine = 0
    if today > target["due_at"]:
        days_overdue = (today - target["due_at"]).days
        fine = days_overdue * OVERDUE_FINE_PER_DAY

    # 状態更新 (Feature Envy: 4 つのオブジェクトを外から書き換え)
    target["returned_at"] = today
    books[target["book_id"]]["available"] = True
    members[member_id]["loans_count"] -= 1

    # 延滞中フラグ更新 (悪臭: ルールが暗黙的)
    member = members[member_id]
    member["is_overdue"] = any(
        l["member_id"] == member_id and l["returned_at"] is None and today > l["due_at"]
        for l in loans
    )

    return fine


# テスト間の状態リセット用 (悪臭: グローバル状態のせいで必要)


def _reset_all() -> None:
    members.clear()
    books.clear()
    loans.clear()
