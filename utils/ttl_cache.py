import time
from collections.abc import Callable, Hashable
from typing import Any


class TTLCache:
    """Кэш значений с временем жизни."""

    def __init__(
        self, ttl_seconds: float, clock: Callable[[], float] = time.monotonic
    ):
        self.ttl_seconds = ttl_seconds
        self.clock = clock
        self._items: dict[Hashable, tuple[float, Any]] = {}

    def get_or_set(
        self,
        key: Hashable,
        factory: Callable[[], Any],
        should_cache: Callable[[Any], bool] = lambda value: True,
    ) -> Any:
        """Возвращает значение по ключу или вычисляет его через factory.

        :param key: ключ кэша.
        :param factory: функция без аргументов, вызывается при промахе или устаревании.
        :param should_cache: решает, сохранять ли вычисленное значение.
        :return: закэшированное или только что вычисленное значение.
        """
        now = self.clock()
        cached = self._items.get(key)
        if cached is not None and now - cached[0] < self.ttl_seconds:
            return cached[1]
        value = factory()
        if should_cache(value):
            self._items[key] = (now, value)
        return value
