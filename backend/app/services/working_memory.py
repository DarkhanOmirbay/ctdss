"""Short-term (working) memory in Redis with an expiry, as proposed in the Assignment 2 architecture."""
from __future__ import annotations

import json

from redis import Redis
from ward.memory import ShortTermMemory


class WorkingMemoryStore:
    def __init__(self, client: Redis, ttl_seconds: int):
        self.client = client
        self.ttl = ttl_seconds

    @staticmethod
    def _key(patient_id: str) -> str:
        return f"ward:stm:{patient_id}"

    def load(self, patient_id: str) -> ShortTermMemory:
        raw = self.client.get(self._key(patient_id))
        return ShortTermMemory.from_dict(json.loads(raw) if raw else None)

    def save(self, patient_id: str, stm: ShortTermMemory) -> None:
        self.client.set(self._key(patient_id), json.dumps(stm.to_dict(), default=str), ex=self.ttl)

    def clear(self, patient_id: str) -> None:
        self.client.delete(self._key(patient_id))

    def seconds_left(self, patient_id: str) -> int | None:
        ttl = self.client.ttl(self._key(patient_id))
        return ttl if ttl and ttl > 0 else None
