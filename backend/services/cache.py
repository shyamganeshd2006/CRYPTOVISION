import threading
import time
from datetime import datetime, timezone

from services.http_client import ApiError


class TTLCache:
    def __init__(self):
        self._data = {}
        self._lock = threading.Lock()  # prevents duplicate API calls

    def get_or_fetch(self, key, ttl, fetch):
        """Returns (value, fetched_at, is_stale)."""
        with self._lock:
            entry = self._data.get(key)
            if entry and time.monotonic() < entry[0]:
                return entry[1:]
            try:
                value = fetch()
            except ApiError:
                if not entry:
                    raise
                # keep old data and wait 60s before trying again
                self._data[key] = (time.monotonic() + 60, entry[1], entry[2], True)
                return entry[1], entry[2], True
            fetched_at = datetime.now(timezone.utc)
            self._data[key] = (time.monotonic() + ttl, value, fetched_at, False)
            return value, fetched_at, False