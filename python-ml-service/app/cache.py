import hashlib
import json
import os
from typing import Any, Optional

import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "3600"))

_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    global _client
    if _client is not None:
        return _client

    try:
        client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        client.ping()
        _client = client
        return _client
    except redis.RedisError:
        return None


def build_cache_key(prefix: str, payload: dict[str, Any]) -> str:
    normalized = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return f"{prefix}:{digest}"


def get_cached_prediction(key: str) -> Optional[dict[str, Any]]:
    client = get_redis_client()
    if client is None:
        return None

    try:
        value = client.get(key)
        if value is None:
            return None
        return json.loads(value)
    except (redis.RedisError, json.JSONDecodeError):
        return None


def set_cached_prediction(key: str, value: dict[str, Any]) -> None:
    client = get_redis_client()
    if client is None:
        return

    try:
        client.setex(key, CACHE_TTL_SECONDS, json.dumps(value))
    except redis.RedisError:
        return
