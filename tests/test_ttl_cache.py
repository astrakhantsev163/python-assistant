from utils.ttl_cache import TTLCache


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_cache_returns_stored_value_within_ttl():
    clock = FakeClock()
    cache = TTLCache(ttl_seconds=60, clock=clock)
    calls = []

    def factory():
        calls.append(1)
        return "value"

    cache.get_or_set("key", factory)
    clock.now = 59
    result = cache.get_or_set("key", factory)

    assert result == "value"
    assert len(calls) == 1


def test_cache_recomputes_after_ttl():
    clock = FakeClock()
    cache = TTLCache(ttl_seconds=60, clock=clock)
    values = iter(["first", "second"])

    cache.get_or_set("key", lambda: next(values))
    clock.now = 60
    result = cache.get_or_set("key", lambda: next(values))

    assert result == "second"


def test_cache_skips_values_rejected_by_predicate():
    cache = TTLCache(ttl_seconds=60, clock=FakeClock())
    values = iter([None, "ok"])

    first = cache.get_or_set(
        "key", lambda: next(values), should_cache=lambda v: v is not None
    )
    second = cache.get_or_set(
        "key", lambda: next(values), should_cache=lambda v: v is not None
    )

    assert first is None
    assert second == "ok"


def test_cache_keeps_keys_separate():
    cache = TTLCache(ttl_seconds=60, clock=FakeClock())

    assert cache.get_or_set("Moscow", lambda: 1) == 1
    assert cache.get_or_set("Kazan", lambda: 2) == 2
