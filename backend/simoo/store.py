"""Armazenamento de cenários e relatórios (memória, ou Redis se REDIS_URL existir)."""
from __future__ import annotations

import json
import os
import uuid
from typing import Any


class Store:
    def __init__(self) -> None:
        self._mem: dict[str, str] = {}
        self._redis = None
        url = os.getenv("REDIS_URL")
        if url:
            try:
                import redis

                self._redis = redis.Redis.from_url(url, decode_responses=True)
                self._redis.ping()
            except Exception:  # noqa: BLE001
                self._redis = None

    def put(self, kind: str, data: dict[str, Any], id_: str | None = None) -> str:
        id_ = id_ or uuid.uuid4().hex[:12]
        raw = json.dumps(data)
        if self._redis:
            self._redis.set(f"simoo:{kind}:{id_}", raw)
        else:
            self._mem[f"{kind}:{id_}"] = raw
        return id_

    def get(self, kind: str, id_: str) -> dict[str, Any] | None:
        raw = self._redis.get(f"simoo:{kind}:{id_}") if self._redis else self._mem.get(f"{kind}:{id_}")
        return json.loads(raw) if raw else None

    def list(self, kind: str) -> list[str]:
        if self._redis:
            return [k.split(":", 2)[2] for k in self._redis.scan_iter(f"simoo:{kind}:*")]
        return [k.split(":", 1)[1] for k in self._mem if k.startswith(f"{kind}:")]
