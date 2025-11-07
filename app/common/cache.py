"""Redis cache utilities"""

import json
from typing import Any

from redis.asyncio import Redis

from app.settings import get_settings

settings = get_settings()


class CacheClient:
    """Redis cache client with common operations"""
    
    def __init__(self) -> None:
        self.redis: Redis | None = None
    
    async def connect(self) -> None:
        """Connect to Redis"""
        self.redis = Redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
        )
    
    async def disconnect(self) -> None:
        """Disconnect from Redis"""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str) -> Any:
        """Get value from cache"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
    ) -> None:
        """Set value in cache with optional TTL (seconds)"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        serialized = json.dumps(value)
        if ttl:
            await self.redis.setex(key, ttl, serialized)
        else:
            await self.redis.set(key, serialized)
    
    async def delete(self, key: str) -> None:
        """Delete key from cache"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        await self.redis.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        return bool(await self.redis.exists(key))
    
    async def incr(self, key: str, amount: int = 1) -> int:
        """Increment counter"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        return await self.redis.incrby(key, amount)
    
    async def expire(self, key: str, ttl: int) -> None:
        """Set expiration on key"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        await self.redis.expire(key, ttl)
    
    async def acquire_lock(
        self,
        lock_key: str,
        ttl: int = 30,
        timeout: int = 10,
    ) -> bool:
        """Acquire distributed lock"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        # Use SET with NX (only if not exists) and EX (expiration)
        return bool(await self.redis.set(lock_key, "1", nx=True, ex=ttl))
    
    async def release_lock(self, lock_key: str) -> None:
        """Release distributed lock"""
        if not self.redis:
            raise RuntimeError("Redis client not connected")
        
        await self.redis.delete(lock_key)


# Global cache client instance
_cache_client: CacheClient | None = None


async def get_cache_client() -> CacheClient:
    """Get or create cache client instance"""
    global _cache_client
    if _cache_client is None:
        _cache_client = CacheClient()
        await _cache_client.connect()
    return _cache_client

