import json
from typing import Optional, Dict, Any

import redis

from .config import settings

redis_cache = redis.from_url(settings.redis_cache_url)


def get_from_cache(key: str) -> Optional[Dict[str, Any]]:
    raw = redis_cache.get(key)
    if not raw:
        return None
    return json.loads(raw)


def set_in_cache(key: str, data: Dict[str, Any], ttl: int = 300) -> None:
    redis_cache.set(key, json.dumps(data), ex=ttl)


def delete_from_cache(key: str) -> None:
    redis_cache.delete(key)
