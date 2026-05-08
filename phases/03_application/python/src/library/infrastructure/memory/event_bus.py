"""In-Process EventBus の実装。"""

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
