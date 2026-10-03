"""Fixed-window rate limiter backed by Redis (used against password guessing)."""
from __future__ import annotations

from redis import Redis


def allow(client: Redis, bucket: str, limit: int, window_seconds: int) -> bool:
    key = f"ward:rate:{bucket}"
    count = client.incr(key)
    if count == 1:
        client.expire(key, window_seconds)
    return count <= limit
