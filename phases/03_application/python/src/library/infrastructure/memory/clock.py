"""Clock の In-Memory / System 実装。"""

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
