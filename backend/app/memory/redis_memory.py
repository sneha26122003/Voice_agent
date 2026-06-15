import json
import redis.asyncio as aioredis
from typing import Any, Optional
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import REDIS_URL

class RedisMemory:
    """
    Working memory  — current task context, active session data.
    Session memory  — conversation history, recent commands.
    Both are TTL-based (auto-expire).
    """

    def __init__(self):
        self._client: Optional[aioredis.Redis] = None

    async def connect(self):
        self._client = await aioredis.from_url(
            REDIS_URL, encoding="utf-8", decode_responses=True
        )
        print("[Redis] Connected")

    async def disconnect(self):
        if self._client:
            await self._client.aclose()

    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Store any value — auto-serialized to JSON."""
        try:
            data = json.dumps(value) if not isinstance(value, str) else value
            await self._client.setex(key, ttl, data)
            return True
        except Exception as e:
            print(f"[Redis] Set error: {e}")
            return False

    async def get(self, key: str) -> Optional[Any]:
        try:
            raw = await self._client.get(key)
            if raw is None:
                return None
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return raw
        except Exception as e:
            print(f"[Redis] Get error: {e}")
            return None

    async def delete(self, key: str) -> bool:
        try:
            await self._client.delete(key)
            return True
        except Exception as e:
            return False

    async def exists(self, key: str) -> bool:
        return bool(await self._client.exists(key))

    async def set_working_memory(self, session_id: str, data: dict):
        """Store current task context — expires in 10 minutes."""
        await self.set(f"working:{session_id}", data, ttl=600)

    async def get_working_memory(self, session_id: str) -> Optional[dict]:
        return await self.get(f"working:{session_id}")

    async def append_session_message(self, session_id: str, role: str, content: str):
        """Add a message to conversation history — expires in 2 hours."""
        key = f"session:{session_id}:messages"
        messages = await self.get(key) or []
        messages.append({"role": role, "content": content})
        if len(messages) > 50:
            messages = messages[-50:]
        await self.set(key, messages, ttl=7200)

    async def get_session_messages(self, session_id: str) -> list[dict]:
        return await self.get(f"session:{session_id}:messages") or []

    async def clear_session(self, session_id: str):
        await self.delete(f"working:{session_id}")
        await self.delete(f"session:{session_id}:messages")

    async def ping(self) -> bool:
        try:
            return await self._client.ping()
        except:
            return False