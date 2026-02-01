import json
from typing import Any, Optional
from src.core.interfaces.cache import ICache
from src.infra.redis import get_redis_client

class RedisCacheService(ICache):
    async def get(self, key: str) -> Optional[Any]:
        redis = await get_redis_client()
        val = await redis.get(key)
        if val:
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return None
        return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        redis = await get_redis_client()
        # We assume value is JSON serializable (primitives or dicts)
        await redis.set(key, json.dumps(value), ex=ttl)
