import time
import asyncio
from functools import wraps
from typing import Callable
from collections import defaultdict

class PerformanceMonitor:

    def __init__(self):
        self.metrics: dict[str, list[float]] = defaultdict(list)

    def track(self, name: str):
        """Decorator — tracks execution time of any async/sync function."""
        def decorator(fn: Callable):
            if asyncio.iscoroutinefunction(fn):
                @wraps(fn)
                async def async_wrapper(*args, **kwargs):
                    start = time.perf_counter()
                    result = await fn(*args, **kwargs)
                    elapsed = (time.perf_counter() - start) * 1000
                    self.metrics[name].append(elapsed)
                    if elapsed > 3000:
                        print(f"[Perf] WARNING: {name} took {elapsed:.0f}ms (target <3000ms)")
                    return result
                return async_wrapper
            else:
                @wraps(fn)
                def sync_wrapper(*args, **kwargs):
                    start = time.perf_counter()
                    result = fn(*args, **kwargs)
                    elapsed = (time.perf_counter() - start) * 1000
                    self.metrics[name].append(elapsed)
                    return result
                return sync_wrapper
        return decorator

    def record(self, name: str, ms: float):
        self.metrics[name].append(ms)

    def get_stats(self, name: str = None) -> dict:
        if name:
            times = self.metrics.get(name, [])
            if not times:
                return {}
            return {
                "name": name,
                "count": len(times),
                "avg_ms": round(sum(times) / len(times), 1),
                "min_ms": round(min(times), 1),
                "max_ms": round(max(times), 1),
                "p95_ms": round(sorted(times)[int(len(times) * 0.95)], 1)
                    if len(times) >= 20 else None,
                "target_met": sum(1 for t in times if t < 3000) / len(times) * 100
            }

        return {
            name: self.get_stats(name)
            for name in self.metrics
        }

    def reset(self):
        self.metrics.clear()

perf = PerformanceMonitor()