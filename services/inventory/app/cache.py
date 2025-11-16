import json
import redis
from typing import Optional, Dict, Any

from .config import settings

redis_cache = redis.from_url(settings.redis_cache_url)


def get_inventory_from_cache(inv_id: str) -> Optional[Dict[str, Any]]:
    raw = redis_cache.get(f"inventory:{inv_id}")
    if not raw:
        return None
    return json.loads(raw)


def set_inventory_cache(inv_id: str, data: Dict[str, Any], ttl: int = 300) -> None:
    redis_cache.set(f"inventory:{inv_id}", json.dumps(data), ex=ttl)


def invalidate_inventory_cache(inv_id: str) -> None:
    redis_cache.delete(f"inventory:{inv_id}")
