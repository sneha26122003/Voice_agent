import asyncio
import psutil
import time
from datetime import datetime

class HealthMonitor:

    def __init__(self):
        self.start_time = time.time()
        self.checks: list[dict] = []

    async def full_check(self) -> dict:
        uptime = round(time.time() - self.start_time)
        cpu    = psutil.cpu_percent(interval=0.1)
        mem    = psutil.virtual_memory()
        disk   = psutil.disk_usage("/")

        services = await self._check_services()

        status = "healthy"
        if cpu > 90 or mem.percent > 90:
            status = "degraded"
        if not services["backend"]:
            status = "unhealthy"

        result = {
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "uptime_seconds": uptime,
            "system": {
                "cpu_percent": cpu,
                "memory_percent": round(mem.percent, 1),
                "memory_used_gb": round(mem.used / 1e9, 2),
                "disk_percent": round(disk.percent, 1),
            },
            "services": services,
            "targets": {
                "voice_accuracy": ">95%",
                "task_completion": ">90%",
                "response_latency": "<3s",
            }
        }

        self.checks.append({
            "timestamp": result["timestamp"],
            "status": status,
            "cpu": cpu,
            "memory": mem.percent,
        })
        if len(self.checks) > 100:
            self.checks = self.checks[-100:]

        return result

    async def _check_services(self) -> dict:
        services = {"backend": False, "redis": False,
                    "postgres": False, "chroma": False}
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                r = await client.get(
                    "http://localhost:8000/health", timeout=2
                )
                services["backend"] = r.status_code == 200
        except:
            pass

        try:
            import redis.asyncio as aioredis
            r = aioredis.from_url("redis://localhost:6379")
            services["redis"] = await r.ping()
            await r.aclose()
        except:
            pass

        try:
            import asyncpg
            conn = await asyncpg.connect(
                "postgresql://postgres:postgres123@localhost:5432/voiceagent",
                timeout=2
            )
            await conn.close()
            services["postgres"] = True
        except:
            pass

        try:
            import chromadb
            client = chromadb.PersistentClient(path="./data/chroma")
            services["chroma"] = True
        except:
            pass

        return services

    def get_history(self) -> list[dict]:
        return self.checks

health_monitor = HealthMonitor()