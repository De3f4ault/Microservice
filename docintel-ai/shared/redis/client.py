"""
Redis client with connection pooling
"""

import redis
from typing import Optional, Any
import logging
from ..utils.logger import setup_logging

logger = setup_logging("redis_client")


class RedisClient:
    """Redis client with connection management"""

    _instance: Optional["RedisClient"] = None
    _client: Optional[redis.Redis] = None

    def __init__(self, url: str = "redis://localhost:6379", **kwargs):
        self.url = url
        self.connection_kwargs = kwargs

    @classmethod
    def get_instance(cls, url: str = None, **kwargs) -> "RedisClient":
        """Get singleton Redis client instance"""
        if cls._instance is None:
            cls._instance = cls(url or "redis://localhost:6379", **kwargs)
        return cls._instance

    def get_client(self) -> redis.Redis:
        """Get Redis client connection"""
        if self._client is None:
            try:
                self._client = redis.Redis.from_url(
                    self.url, decode_responses=True, **self.connection_kwargs
                )
                # Test connection
                self._client.ping()
                logger.info(f"✅ Redis connected to {self.url}")
            except Exception as e:
                logger.error(f"❌ Redis connection failed: {e}")
                raise

        return self._client

    def close(self):
        """Close Redis connection"""
        if self._client:
            self._client.close()
            self._client = None
            logger.info("✅ Redis connection closed")


# Global Redis client
def get_redis_client(url: str = None) -> redis.Redis:
    """Get global Redis client instance"""
    client = RedisClient.get_instance(url)
    return client.get_client()

