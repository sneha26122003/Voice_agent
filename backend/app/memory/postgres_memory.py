import json
import asyncpg
from typing import Any, Optional
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import POSTGRES_URL

class PostgresMemory:
    """
    Long-term memory  — user preferences, facts, learned behaviors.
    Workflow memory   — past command history, results, patterns.
    """

    def __init__(self):
        self._pool = None

    async def connect(self):
        self._pool = await asyncpg.create_pool(POSTGRES_URL, min_size=2, max_size=10)
        print("[PostgreSQL] Connected")

    async def disconnect(self):
        if self._pool:
            await self._pool.close()

    async def store_memory(self, key: str, value: Any, category: str = "general") -> bool:
        try:
            data = json.dumps(value) if not isinstance(value, str) else value
            async with self._pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO memories (key, value, category, updated_at)
                    VALUES ($1, $2, $3, NOW())
                    ON CONFLICT (key) DO UPDATE
                    SET value = $2, category = $3, updated_at = NOW()
                """, key, data, category)
            return True
        except Exception as e:
            print(f"[PostgreSQL] Store error: {e}")
            return False

    async def get_memory(self, key: str) -> Optional[Any]:
        try:
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT value FROM memories WHERE key = $1", key
                )
                if row:
                    try:
                        return json.loads(row["value"])
                    except:
                        return row["value"]
            return None
        except Exception as e:
            print(f"[PostgreSQL] Get error: {e}")
            return None

    async def search_memories(self, category: str = None, limit: int = 20) -> list[dict]:
        try:
            async with self._pool.acquire() as conn:
                if category:
                    rows = await conn.fetch(
                        "SELECT key, value, category, updated_at FROM memories "
                        "WHERE category = $1 ORDER BY updated_at DESC LIMIT $2",
                        category, limit
                    )
                else:
                    rows = await conn.fetch(
                        "SELECT key, value, category, updated_at FROM memories "
                        "ORDER BY updated_at DESC LIMIT $1", limit
                    )
                return [dict(r) for r in rows]
        except Exception as e:
            print(f"[PostgreSQL] Search error: {e}")
            return []

    async def delete_memory(self, key: str) -> bool:
        try:
            async with self._pool.acquire() as conn:
                await conn.execute("DELETE FROM memories WHERE key = $1", key)
            return True
        except Exception as e:
            return False

    async def save_workflow(self, name: str, command: str,
                            results: list, status: str = "completed") -> int:
        try:
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow("""
                    INSERT INTO workflows (name, command, results, status)
                    VALUES ($1, $2, $3, $4) RETURNING id
                """, name, command, json.dumps(results), status)
                return row["id"]
        except Exception as e:
            print(f"[PostgreSQL] Workflow save error: {e}")
            return -1

    async def get_recent_workflows(self, limit: int = 10) -> list[dict]:
        try:
            async with self._pool.acquire() as conn:
                rows = await conn.fetch(
                    "SELECT * FROM workflows ORDER BY created_at DESC LIMIT $1",
                    limit
                )
                return [dict(r) for r in rows]
        except Exception as e:
            return []

    async def ping(self) -> bool:
        try:
            async with self._pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except:
            return False