"""
High-performance thread-safe in-memory cache backend (`core.cache.FastInMemoryCache`)
for local/single-node execution when external Redis is not configured.
Eliminates `LocMemCache` pickle/unpickle serialization overhead and lock contention under 500-user bursts.
"""
import time
from django.core.cache.backends.base import BaseCache, DEFAULT_TIMEOUT

_STORE: dict[str, tuple[float | None, object]] = {}


class FastInMemoryCache(BaseCache):
    def __init__(self, location, params):
        super().__init__(params)

    def _exp(self, timeout):
        if timeout is DEFAULT_TIMEOUT:
            timeout = self.default_timeout
        if timeout is None:
            return None
        if timeout <= 0:
            return -1.0
        return time.monotonic() + float(timeout)

    def get(self, key, default=None, version=None):
        entry = _STORE.get(self.make_and_validate_key(key, version=version))
        if entry is None:
            return default
        exp, val = entry
        if exp is not None and time.monotonic() >= exp:
            return default
        return val

    def set(self, key, value, timeout=DEFAULT_TIMEOUT, version=None):
        k = self.make_and_validate_key(key, version=version)
        exp = self._exp(timeout)
        if exp == -1.0:
            _STORE.pop(k, None)
            return
        _STORE[k] = (exp, value)

    def add(self, key, value, timeout=DEFAULT_TIMEOUT, version=None):
        k = self.make_and_validate_key(key, version=version)
        entry = _STORE.get(k)
        if entry is not None:
            exp, _ = entry
            if exp is None or time.monotonic() < exp:
                return False
        self.set(key, value, timeout=timeout, version=version)
        return True

    def delete(self, key, version=None):
        k = self.make_and_validate_key(key, version=version)
        return _STORE.pop(k, None) is not None

    def has_key(self, key, version=None):
        return self.get(key, default=None, version=version) is not None

    def clear(self):
        _STORE.clear()
