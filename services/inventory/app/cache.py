import json
from typing import Optional, Dict, Any

import redis

from .config import settings

redis_cache = redis.from_url(settings.redis_cache_url)


def get_inventory_from_cache(ing_id: str) -> Optional[Dict[str, Any]]:
    key = f"inventory: {ing_id}"
    raw = redis_cache.get(key)
    if not raw:
        return None
    return json.loads(raw)


def set_inventory_cache(ing_id: str, data: Dict[str, Any], ttl: int = 300) -> None:
    key = f"inventory:{ing_id}"
    redis_cache.set(key, json.dumps(data), ex=ttl)


def invalidate_inventory_cache(ing_id: str) -> None:
    key = f"inventory:{ing_id}"
    redis_cache.delete(key)
