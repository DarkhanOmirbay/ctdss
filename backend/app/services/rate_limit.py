"""Fixed-window counters backed by Redis (used against password guessing)."""
from __future__ import annotations

from redis import Redis


def _key(bucket: str) -> str:
    return f"ward:rate:{bucket}"


def exceeded(client: Redis, bucket: str, limit: int) -> bool:
    """True once `limit` events have been recorded in the bucket's current window."""
    count = client.get(_key(bucket))
    return count is not None and int(count) >= limit


def hit(client: Redis, bucket: str, window_seconds: int) -> int:
    """Records one event. The window starts at the first event and is not extended by later ones."""
    key = _key(bucket)
    # one transaction, so a counter can never be left without its expiry
    with client.pipeline() as pipe:
        pipe.incr(key)
        pipe.expire(key, window_seconds, nx=True)
        count, _ = pipe.execute()
    return int(count)
