import redis.asyncio as redis
from src.core.config import settings
import hashlib
from typing import Optional

class ResponseCache:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

    def _get_hash(self, text: str) -> str:
        return hashlib.sha256(text.lower().strip().encode()).hexdigest()

    async def get(self, query: str) -> Optional[str]:
        return await self.redis.get(f"cache:{self._get_hash(query)}")

    async def set(self, query: str, answer: str, expire: int = 3600):
        await self.redis.set(f"cache:{self._get_hash(query)}", answer, ex=expire)
