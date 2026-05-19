"""Clock の In-Memory / System 実装。

Python 学習者向けメモ — なぜ Clock を抽象化するか:
- date.today() のような「現在時刻取得」を直接呼ぶと、テストが「今の日付」に依存して壊れる
  (例: 5/1 に書いたテストが 5/20 に走ると延滞判定が変わる)
- Clock を Port にして注入すれば、本番では SystemClock、テストでは FixedClock を渡せる
- これは「副作用 (時刻取得) を境界で扱う」という Clean Architecture の典型例
"""

from __future__ import annotations

from datetime import date

from library.application.ports import Clock


class SystemClock(Clock):
    """本番用。実時刻を返す。"""

    def today(self) -> date:
        return date.today()


class FixedClock(Clock):
    """テスト用。指定した日付を常に返す。"""

    def __init__(self, today: date) -> None:
        self._today = today

    def today(self) -> date:
        return self._today

    def advance(self, days: int) -> None:
        from datetime import timedelta

        self._today += timedelta(days=days)
