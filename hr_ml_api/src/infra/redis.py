from redis import asyncio as aioredis
from src.core.config import settings

_redis_pool = None

async def init_redis_pool():
    global _redis_pool
    _redis_pool = aioredis.ConnectionPool.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20 
    )

async def get_redis_client() -> aioredis.Redis:
    if _redis_pool is None:
        await init_redis_pool()
    return aioredis.Redis(connection_pool=_redis_pool)

async def close_redis_pool():
    global _redis_pool
    if _redis_pool:
        await _redis_pool.disconnect()
        _redis_pool = None