from app.memory.redis_memory import RedisMemory
from app.memory.postgres_memory import PostgresMemory
from app.memory.chroma_memory import ChromaMemory
from typing import Any, Optional

class MemoryManager:
    """
    Single interface for all memory operations.
    Agents call this — no need to know which DB is being used.
    """

    def __init__(self):
        self.redis = RedisMemory()
        self.postgres = PostgresMemory()
        self.chroma = ChromaMemory()
        self._connected = False

    async def connect(self):
        errors = []
        try:
            await self.redis.connect()
        except Exception as e:
            errors.append(f"Redis: {e}")
            print(f"[MemoryManager] Redis unavailable: {e}")

        try:
            await self.postgres.connect()
        except Exception as e:
            errors.append(f"PostgreSQL: {e}")
            print(f"[MemoryManager] PostgreSQL unavailable: {e}")

        try:
            await self.chroma.connect()
        except Exception as e:
            errors.append(f"ChromaDB: {e}")
            print(f"[MemoryManager] ChromaDB unavailable: {e}")

        self._connected = True
        print(f"[MemoryManager] Ready — errors: {errors or 'none'}")

    async def disconnect(self):
        await self.redis.disconnect()
        await self.postgres.disconnect()

    async def remember(self, key: str, value: Any,
                       permanent: bool = False) -> bool:
        """
        permanent=False → Redis (session, expires in 1hr)
        permanent=True  → PostgreSQL (forever)
        """
        if permanent:
            return await self.postgres.store_memory(key, value)
        else:
            return await self.redis.set(key, value, ttl=3600)

    async def recall(self, key: str,
                     permanent: bool = False) -> Optional[Any]:
        if permanent:
            return await self.postgres.get_memory(key)
        val = await self.redis.get(key)
        if val is None:
            val = await self.postgres.get_memory(key)
        return val

    async def forget(self, key: str):
        await self.redis.delete(key)
        await self.postgres.delete_memory(key)

    async def search_knowledge(self, query: str, n: int = 3) -> list[dict]:
        return await self.chroma.search(query, n_results=n)

    async def store_interaction(self, command: str, response: str,
                                session_id: str = "default"):
        await self.chroma.add_interaction(command, response, session_id)
        await self.postgres.save_workflow(
            name=command[:50],
            command=command,
            results=[{"response": response}]
        )

    async def get_context_for(self, query: str) -> str:
        return await self.chroma.get_relevant_context(query)

    async def set_working(self, session_id: str, data: dict):
        await self.redis.set_working_memory(session_id, data)

    async def get_working(self, session_id: str) -> Optional[dict]:
        return await self.redis.get_working_memory(session_id)

    async def add_message(self, session_id: str, role: str, content: str):
        await self.redis.append_session_message(session_id, role, content)

    async def get_messages(self, session_id: str) -> list[dict]:
        return await self.redis.get_session_messages(session_id)

    async def health(self) -> dict:
        return {
            "redis": await self.redis.ping(),
            "postgres": await self.postgres.ping(),
            "chroma_docs": self.chroma.count(),
        }

memory_manager = MemoryManager()