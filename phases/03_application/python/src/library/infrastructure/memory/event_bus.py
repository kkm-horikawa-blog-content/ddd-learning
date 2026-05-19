"""In-Process EventBus の実装。

Python 学習者向けメモ — このファイルで登場する Python 機能:
- collections.abc.Callable[[E], None]:
    関数 (= 呼び出し可能オブジェクト) の型を表す。
    `Callable[[引数の型のリスト], 戻り値の型]` という形。
    ここでは「E 型を 1 引数で受け取って何も返さない関数」= ハンドラの型
- dict.setdefault(key, default):
    キーが存在すれば値を返し、存在しなければ default をセットして返す。
    `dict[key] = dict.get(key, []) + [item]` の代わりにシンプルに書ける
- def subscribe[E](self, ...):
    Python 3.12+ のメソッド型パラメータ構文。`subscribe[BookBorrowed](...)` のように
    型を結びつけて呼ぶことで、handler の引数型が自動的に推論される
"""

from __future__ import annotations

from collections.abc import Callable

from library.application.ports import EventBus


class InProcessEventBus(EventBus):
    """同一プロセス内で同期的にイベントを配信する EventBus。

    Phase 4 で Outbox + Kafka 等に進化させる。
    """

    def __init__(self) -> None:
        self._handlers: dict[type, list[Callable[[object], None]]] = {}
        self._published: list[object] = []  # テスト用にも貯める

    def subscribe[E](self, event_type: type[E], handler: Callable[[E], None]) -> None:
        self._handlers.setdefault(event_type, []).append(handler)  # type: ignore[arg-type]

    def publish(self, event: object) -> None:
        self._published.append(event)
        for handler in self._handlers.get(type(event), []):
            handler(event)

    def publish_all(self, events: list[object]) -> None:
        for e in events:
            self.publish(e)

    @property
    def published(self) -> list[object]:
        return list(self._published)
